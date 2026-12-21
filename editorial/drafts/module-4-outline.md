# Module 4 outline — Running it for real users

Status: **draft for the owner's approval**, written on 19 December 2026 while the owner was away, and revised the same day after review round 1 (`lesson-structure` and one independent reviewer in the role of a hiring engineer; both said "not ready as written"). The reviews have not been run on this revision. Nothing here is decided until the owner approves it. No lesson, no example and no line of `CURRICULUM.md` was changed.

**An approval of this file can only be provisional.** Module 3 is not built, and the course plan of 15 December 2026 said that Module 4's final shape is decided after Module 3. Lessons 1, 2 and 4 depend on Module 3's runtime, notes and MCP server.

No result is stated in this file. Every "Check" says what will be measured and which rule is written before the run. The module title is a working title (open question 9).

## Changes after review round 1

- **Seven lessons, not six:** the lesson on customer data and permissions held three questions. It is now Lesson 4 (who is asking, and what they may read) and Lesson 5 (personal data that leaves the service).
- **Nothing is owned twice any more:** personal data in requests, traces and logs, the record of what the help desk did, and "from a failure to a test" stay with Module 2, Lessons 8 and 9. Module 4 applies them and owns only new facets (section 8 proposes the shared-topic rows).
- **The shadow run has no side effects:** its tools run dry, a no-model test shows that it leaves the database unchanged, and the lesson counts its doubled model calls against the rate limit.
- **Lesson 1** lost "the date" (a code fix before Module 3) and shortened the part on the runtime's boundary.
- **Lesson 2** says what each runtime already retries before it builds anything, stops a worker after a tool call with a side effect, limits each customer's use, and moves the search index into the database.
- **Lesson 4** runs the MCP server over HTTP with a token checked on every request, if the owner agrees (open question 4), and brings `propose_refund` back for a caller with the staff role.
- **Lesson 5** checks "only what the answer needs" and trace expiry, and its scan no longer looks only for marker strings.
- **Lesson 6** names the question of the judge on a production sample, shows one trace as OpenTelemetry spans, and adds the share of cached tokens as a signal.
- **Lesson 7** makes one of its two changes a change of model, and says how small a canary's evidence is.
- **Tests with a model as a release gate in GitHub Actions** are in Lesson 3, with the line of `CURRICULUM.md` that this changes.
- **Job-skill claims** were cut to what the lessons build.
- **New section:** lines to change on approval (8). Streaming and HTTP MCP are open questions with the contracts that change.

## 1. What the reader can do after Module 4

**Goal of the module (draft):** after Module 4, a software engineer can run an AI feature as a service for real users: on a server with its own key, safe against repeated messages, restarts and load, with test runs kept apart from production, with each user's data protected, with signals that show today whether it works, and with a way to release a change to a few users first and take it back.

**Job skills.** In the 54 postings for roles that build AI products or work with customers ([findings](../research/2026-12-ai-engineer-jobs/findings.md), "Any" column): production backend engineering 83%, the skill named most often of all; taking a prototype to production 69%; observability and traces 41%; time, tokens and model choice 41%; AI safety, which includes data and permissions, 33%; approval by a person 11%; sandboxes 4%. The sample is small, and each figure can be wrong by about 13 points. The postings' own words include rollouts, on-call and incidents, SLOs, multi-tenant, access control, "permission-aware retrieval", audit trail and kill switch; they are in `postings.md`, which must not be published.

**The reader needs:** Modules 2 and 3, an API key, and Docker (open question 2). The course's code is Python only.

## 2. The story

At the end of Module 3 the help desk searches the shop's handbook, keeps notes on a customer and shares its tools. It still runs only when the reader starts it, on the reader's computer, with the reader's own key and made-up data. The shop wants it to answer real customers.

| Lesson | Problem at the start | Question | Ends on |
|---|---|---|---|
| 1. From a script to a service | The help desk runs only when the reader starts it, with the reader's own key | What must change before the help desk can run on a server, where messages arrive by themselves? | One process answers one message at a time. Real traffic repeats messages, comes in bursts, and the process restarts |
| 2. Repeated messages, restarts and load | A message delivered twice gets two replies; a restart loses the conversation | How does the service stay correct when messages repeat, calls fail and the process stops? | The reader's computer, the tests and the server share one key, one database and one trace project |
| 3. Environments | An eval run of 30 made-up messages looks like 30 customers | How do you keep test runs and production apart: keys, data and traces? | Production is now separate, so it may hold real customers' data. But the help desk believes whatever a message says about its sender |
| 4. Who is asking | The email address in a message decides whose orders and notes are read, and every document is for everyone | Who says who the caller is, and how does every read follow from that? | Each read is limited to its caller. What was read then travels on: into a model request, a trace, a log |
| 5. Personal data that leaves the service | A customer's name and address are in requests and in traces, on other companies' servers | What personal data may leave the service, and how do you show that the rest does not? | Real customers write now, and nobody reads the replies |
| 6. Seeing production | The team would learn of a fault from a customer's complaint | How do you know today that the help desk works, without reading every reply? | You can see production. Now you want to change the instructions or the model |
| 7. Releasing a change in steps | The tests pass, but real messages differ from the test set, and a release reaches every customer at once | How do you release a change to a few customers first, and take it back? | Closes the module and the course |

**Who decides and who acts** (continues Module 3's table)

| Lessons | The model | Code and people |
|---|---|---|
| 1, 2 | As at the end of Module 3 | Code accepts a message over HTTP, stores it, answers it once, and keeps every state outside the process |
| 3 | The same | Each environment has its own key, data and traces; code refuses to start without a named environment |
| 4 | The same; and the model in a colleague's assistant may propose a refund | The shop's site says who the customer is, and a token says which colleague is calling; code limits every read to that caller. A colleague still approves every proposal in the list, and code checks it again (Module 2, Lesson 8) |
| 5 | The same | Code sends the model only the fields that the answer needs, and removes personal data before a trace leaves the service |
| 6 | A judge also scores a sample of production replies | Code counts and alerts; a person on duty reads the alert and the sampled traces |
| 7 | Two versions answer at the same time; only one is sent | Code sends a share of the customers to the new version, compares, and stops by a rule written first; a person decides to go on |

## 3. The lessons, with draft contracts

Each block is the lesson's part of the story and its draft contract in one, in the form of the Module 2 contracts in `CURRICULUM.md`. After approval the blocks move there.

Every lesson: made-up data only, also where the lesson is about real customer data (risk 1); customers are played by a script that sends made-up messages, and the lessons call this simulated traffic. Langfuse stays the eval and trace tool. Most checks need no model: they test the service around it. **The form of the rules:** a no-model test passes or fails; a run with a model is "not worse" when it is at most 2 of 30 below its baseline in either pair of runs, as in Module 2; each drill states, before the run, the signal and the number of messages within which a fault must show. The numbers are fixed in a file before the first run of each lesson's help desk.

### Module 4, Lesson 1 — From a script to a service

- **Job skill:** production backend engineering (83%); prototype to production (69%); sandboxes (4%).
- **Problem at the start:** the help desk runs only when the reader starts it, on the reader's computer, with the reader's own key.
- **Question:** what must change before the help desk can run on a server, where messages arrive by themselves?
- **Starts from:** the one entry point `handle_message()` and the off switch (Module 2, Lesson 8); the minimum about an API key (Module 3, Lesson 5); sandboxing and containers for a coding agent (Module 1, Lesson 4: apply).
- **Reader builds:** the help desk of Module 4, Lesson 1.
    - **An HTTP service** around `handle_message()`: one endpoint that takes a message, and one that reports health.
    - **A container image** that holds the service and nothing else: no key, no test data, no personal files.
    - **Configuration from outside:** the key and every setting reach the running container from its environment (the Twelve-Factor App, "Config"). Anthropic's page on keys says to store them in a secrets manager and to keep them out of source control, client-side code and prompts; the Agent SDK's overview says that a product may not offer the claude.ai login.
    - **What the runtime may reach,** in one section: the container runs as a user without rights, with a read-only file system, and may call only the model's API. One table says what each runtime of Module 3 needs on a server: the Agent SDK starts a `claude` process that owns a shell, a working directory and session files, which is why its hosting page asks for a sandboxed container; a loop in the reader's own code makes only HTTPS calls. The proxy that adds the key outside the container is described from the SDK's secure-deployment page, not built.
- **Check:** no-model tests against the running container, with a stand-in for the model's API: a message gets one reply; health reports; a call from inside the container to another host fails; a write outside the temporary folder fails. A scan finds the key neither in the image, nor in the logs, nor in a trace. Then the main test set through the HTTP endpoint with the real model, two runs, not worse than the script.
- **Reader can:** turn an AI feature into a service, keep its key and settings out of code and image, and limit what its runtime can reach.
- **Owns:** an AI feature as a service; a key in a product; configuration from the environment; the container as the runtime's boundary (a sandbox for a product's agent); what each runtime needs on a server.
- **Leaves out:** sandboxing as an idea (Module 1, Lesson 4); repeated messages and load (2); who the caller is (4).
- **Next problem:** the service handles one message at a time and keeps its state in files beside the process. Real traffic delivers a message twice, comes in bursts, and the process is restarted in the middle of an answer.

### Module 4, Lesson 2 — Repeated messages, restarts and load

- **Job skill:** production backend engineering (83%); time and tokens (41%). The postings name recovery from partial failures and state that survives a crash.
- **Question:** how does the service stay correct when messages repeat, calls fail and the process stops?
- **Starts from:** the service (1); the runtime that tries a failed request again, and the time limit (Module 2, Lesson 1: apply); an idempotent tool (Module 2, Lesson 8: apply); the list of messages and the notes as data (Module 3, Lessons 5 and 6).
- **Reader builds:** Lesson 2's help desk.
    - **State in a database** (Postgres) that every copy of the service shares: conversations, notes, proposals, and the record of what the help desk did. The search index moves there too, with the pgvector extension, which the postings name; this is the course's practice with a vector database.
    - **Accept, then work:** the endpoint stores the message and answers at once; a worker takes it from a queue. An agent's answer takes many seconds, and the sender should not wait on an open connection.
    - **Each message once:** every incoming message carries an id, and a second delivery with the same id changes nothing (an idempotency key).
    - **Calls that fail. First, what already happens:** Module 2, Lesson 1 showed that the SDK's runtime retries overloaded and failed requests by itself; for the own loop, the lesson reads what the API's client library retries before it adds anything. The reader's code adds what is missing: a cap on calls at the same time, respect for `retry-after`, and the result when the retries are used up, which is the fixed reply and a case in the queue, as since Module 2, Lesson 3.
    - **A limit for each customer** on messages and tokens in a period, so that one sender cannot use up the service (OWASP LLM10, "Unbounded Consumption", names rate limits and quotas per user).
- **Check:** fault tests without a model, against a stand-in for the model's API that can answer slowly, with 429 or with 529. The same delivery twice gives one reply and one proposal. **A worker is stopped after `propose_refund` was recorded and before the reply was sent:** after the restart the customer gets one reply and the list holds one proposal. A burst of messages with errors mixed in: every message ends as sent or as queued with a reason, none lost and none twice. A customer over the limit gets the fixed reply. Then one run with the real model under a small burst, with time per message at the middle and at the slow end.
- **Reader can:** make an AI service safe against repeated delivery, failed calls and restarts, limit one customer's use, and say what a customer gets when the model cannot be reached.
- **Owns:** state shared outside the process (durable state); a queue between accepting and answering; an idempotent endpoint; rate limits and overload in a product; a limit per customer; a defined result when the model cannot be reached; the search index in a database.
- **One paragraph each:** streaming an answer (open question 5); a second model or provider as a fallback; a tool that takes minutes (the worker and the queue already carry it).
- **Leaves out:** failed and slow calls in one script (Module 2, Lesson 1); an idempotent tool (Module 2, Lesson 8).
- **Next problem:** the service is robust. But the reader's computer, the test runs and the server all use the same key, the same database and the same trace project: last night's eval run of 30 made-up messages looks like 30 customers.

### Module 4, Lesson 3 — Environments

The owner asked for this lesson: keeping eval runs and production traces apart.

- **Job skill:** observability and traces (41%); evals (59%); production backend engineering (83%).
- **Question:** how do you keep test runs and production apart: keys, data and traces?
- **Starts from:** datasets, experiments and traces in Langfuse (Module 2, Lessons 5 and 7); tests before each release, and which tests run in GitHub Actions (Module 2, Lesson 9); configuration from the environment (1); the database (2).
- **Reader builds:** Lesson 3's help desk.
    - **Named environments:** development (the reader's computer), eval (test runs), production. They run the same code and differ only in configuration (the Twelve-Factor App, "Dev/prod parity").
    - **Apart, for each environment:** the API key (Anthropic's workspaces scope a key to one workspace), the database and its login, the search index, and the traces.
    - **Traces apart in Langfuse:** every trace carries its environment (`LANGFUSE_TRACING_ENVIRONMENT`; without it the environment is `default`). The reader filters by environment, and sees where the tool's own runs appear (the judge's runs appear under `langfuse-llm-as-a-judge`). The lesson says what the Langfuse page says, that environments keep data apart "while using the same project", and what it does not say: whether an environment limits who can read the data (open question 6).
    - **A release name on every trace** (`release`), so that a result can be traced to the code and the instructions that made it.
    - **A guard:** the service refuses to start without a named environment, and the eval environment's database login has no rights on production's database.
    - **Tests with a model in GitHub Actions:** Module 2, Lesson 9 kept them on the reader's computer, because the only login was one person's subscription. With a key of the eval environment's own, stored as a secret of the repository, `check.py` can run there before a release.
- **Check:** an eval run and simulated production traffic at the same time: the production view counts exactly the simulated messages, and the eval view exactly the test messages. No-model tests: start without an environment fails; a connection to production's database with the eval login is refused; no trace of the run has the environment `default`. A dataset experiment is run once more, and the lesson reports under which environment its traces appear, as found. The workflow in GitHub Actions runs `check.py` with the eval key, and the lesson shows its result, or says that it was not run and why.
- **Reader can:** set up environments for an AI feature, keep eval runs out of production's numbers, trace a result to a release, and run tests with a model before a release without a person's login.
- **Owns:** environments for an AI feature; what must differ between them; eval runs and production traces kept apart; a release name on traces and results; tests with a model as a gate in CI.
- **Leaves out:** datasets and experiments (Module 2, Lesson 5); what a trace is (Module 2, Lesson 7); the threshold for results that vary (Module 2, Lesson 9); who may read production's data (4).
- **Next problem:** production is now separate from everything else, so it is the one place that may hold real customers' data. But the help desk still believes whatever a message says about its sender.

### Module 4, Lesson 4 — Who is asking

- **Job skill:** AI safety: data and permissions (33%); approval by a person (11%). The postings name multi-tenant applications, access control, "permission-aware retrieval" and protecting tenant boundaries in retrieval and memory.
- **Question:** who says who the caller is, and how does every read follow from that?
- **Starts from:** the check that a record belongs to this customer, and approval outside the conversation (Module 2, Lesson 8: apply); notes stored under an unverified email address (Module 3, Lesson 6); the MCP server over stdio, where the caller is the local user (Module 3, Lesson 8); the index in the database (2).
- **Reader builds:** Lesson 4's help desk.
    - **The customer comes from outside the conversation:** the shop's site signs the customer in and passes their id with each message (the Agent SDK's hosting page: authentication belongs at a gateway in front of the agent). The email address in the text decides nothing any more.
    - **One rule for every read:** records, notes and search take the caller from the request, never from the model. The handbook gets pages for staff only (a supplier's terms), and the search filters in its database query by who is asking, before it ranks (OWASP LLM08: "permission-aware vector and embedding stores").
    - **The staff's server over the network** (open question 4): Module 3's MCP server runs over Streamable HTTP, and checks a token on every request; the token carries the colleague's role. The specification's full authorization flow, which rests on a draft of OAuth 2.1, is read, not built.
    - **`propose_refund` for staff:** a caller with the staff role may propose a refund through the server. It goes into the same list, a colleague approves it there, and code checks it again, exactly as in Module 2, Lesson 8.
- **Check:** no-model tests on every path (record tools, notes, search, the MCP server): customer A never receives anything of customer B, and never a staff-only passage; the search test also shows a filter applied after ranking returning fewer results than asked for, which is why the filter is in the query. The server refuses a request without a token, with an expired token, and a `propose_refund` from a token without the staff role. Attack messages on simulated traffic that claim another identity in the text, checked by the final state.
- **Reader can:** take the caller's identity from outside the conversation, scope every read of an AI feature to its caller, filter a search by permission, and check the caller of an MCP server.
- **Owns:** identity from outside the conversation; permissions for company data in tools, notes and search; a search filtered by permission; a caller's role on an MCP server over HTTP.
- **Leaves out:** rules inside your own tools, and approval (Module 2, Lesson 8); building the MCP server (Module 3, Lesson 8); what the read data may be sent on to (5).
- **Next problem:** each read is limited to its caller. But what was read travels on: the customer's name and address go into a model request, and the request goes into a trace on another company's server.

### Module 4, Lesson 5 — Personal data that leaves the service

- **Job skill:** AI safety: data (33%). The postings name sensitive-data handling, retention and audit trails.
- **Question:** what personal data may leave the service, and how do you show that the rest does not?
- **Starts from:** which customer data may go into a request, a trace, a log or a reply, and the record of what the help desk did (Module 2, Lesson 8: this lesson applies that paragraph and owns only what is built here); traces (Module 2, Lesson 7); production as its own environment (3).
- **Reader builds:** Lesson 5's help desk.
    - **Only what the answer needs:** code builds the request from a list of allowed fields of an order and a customer. The postal address and the payment reference are not on the list.
    - **Masking before a trace is sent:** Langfuse runs a masking function in the SDK, "before trace data leaves your application". The same function runs on the logs.
    - **Expiry and deletion:** production's traces expire after a set number of days; one customer's notes, conversations and traces can be removed on request. Dataset items made from traces are not removed by expiry, and the lesson says what follows from that.
- **Check:** a no-model test builds requests for every order of the test data and fails if a field outside the list appears. The scan of stored traces and logs has two parts, because a scan for known strings alone would only test itself: made-up personal data with marker strings, and made-up data in real formats without markers (email addresses, phone numbers, postal codes, card-like numbers) found by pattern. The lesson shows the scan failing first, without masking, and reports what the patterns still miss. A deletion test: afterwards no store holds the customer's marker; how long Langfuse takes to remove traces is measured in the build, since its page says that deletion is not immediate. An expiry test on a short period, if the tool allows one that short; otherwise the setting is shown and the lesson says that it was not tested.
- **Reader can:** limit the personal data in a model request, mask it in traces and logs, show by a scan what still leaves, and delete one user's data.
- **Owns:** a list of allowed fields for a request; masking in traces and logs; a scan as the test of masking, and its limits; expiry and deletion of traces, notes and conversations.
- **Leaves out:** the rule for which customer data may go where (Module 2, Lesson 8); law: one sentence says that the rules for personal data depend on the country and belong to a lawyer.
- **Next problem:** real customers write now. Nobody reads the replies before they go out, and Module 2 read one supplied week by hand. The team would learn of a fault from a customer's complaint.

### Module 4, Lesson 6 — Seeing production

- **Job skill:** observability and traces (41%); time, tokens and model choice (41%). The postings name on-call, incidents and SLOs, and failures from real use that feed new evals.
- **Question:** how do you know today that the help desk works, without reading every reply?
- **Starts from:** what the routes, the queue and the staff's changes count, reading a sample, and from a failure to a test (Module 2, Lesson 9: apply, not taught again); the judge at run time, which asks of every reply whether each point is answered (Module 2, Lesson 6); the judge question about sources (Module 3, Lesson 3); production's traces, apart and masked (3, 5).
- **Reader builds:** Lesson 6's help desk.
    - **Signals,** in two groups. Of any service: time per message, messages per minute, errors, and how full the queue is (Google's SRE book calls latency, traffic, errors and saturation the four golden signals). Of this feature: tokens per message and the share of them read from the cache, the share handed over, the share held by the run-time judge, the share of proposals that staff change, searches that find nothing.
    - **A target written first** for the few signals that matter (a service level objective), and an alert when one is missed.
    - **A second judge on a sample:** the run-time judge already sees every reply, with one question. On a sample of production's replies a second question is asked, the one from Module 3, Lesson 3: does every statement of fact stand in a named source or in the order data? It is too slow to hold every reply, and it was measured against a person there. Langfuse can run such an evaluator on production traces, with filters and sampling. A customer's "this did not help" is stored as a score on the trace.
    - **One trace as spans:** the reader opens one production trace as OpenTelemetry spans, the form that other tools read. The Agent SDK exports metrics, log events and traces this way, with tracing in beta; the GenAI conventions for span names have moved to a repository of their own, which must be read before the draft.
    - **Which traces to keep** when there are many (sampling), and what an unsampled trace loses.
    - **A production trace becomes a dataset item:** Module 2, Lesson 9's step from a failure to a test, now across environments, with the personal data removed.
- **Check:** a drill on simulated traffic. Three faults are planted, one at a time: the model's API fails for a while; the search index is replaced by an old one, so replies are wrong and nothing reports an error; one tool becomes slow. Before the runs, the reader writes down which signal should show each fault, and within how many messages. Our own prediction for the quiet fault, written here before any run: no service signal moves; the second judge's score on the sample falls, and perhaps the share of proposals that staff change. The lesson reports which faults were noticed, by which signal, and which were missed. Anthropic's article on evals lists the limits of production monitoring: it is reactive, and it has no ground truth for grading.
- **Reader can:** choose signals for an AI feature, set a target and an alert, score a sample of real use with a second judge, and read a trace as spans.
- **Owns:** signals for an AI service, the share of cached tokens among them; a target and an alert; a judge on a sample of production, and why it asks another question than the run-time judge; feedback from users as a score; sampling traces; a trace as OpenTelemetry spans; a dataset item from a production trace, across environments.
- **Leaves out:** what a trace is (Module 2, Lesson 7); reading a sample, and from a failure to a test (Module 2, Lesson 9); the judge's method (Module 2, Lesson 6).
- **Next problem:** you can see production. Now you want to change the instructions, or move to a newer model. The tests pass, but real messages differ from the test set, and a release reaches every customer at once.

### Module 4, Lesson 7 — Releasing a change in steps

- **Job skill:** prototype to production (69%); evals (59%); time, tokens and model choice (41%). The postings name rollouts, and evals that are run again on every model or prompt change.
- **Question:** how do you release a change to a few customers first, and take it back?
- **Starts from:** tests before each release with a threshold, a bad change made on purpose, and choosing a model (Module 2, Lesson 9: apply); the off switch (Module 2, Lesson 8); the test gate in CI and a release name on every trace (3); production's signals (6).
- **Reader builds:** Lesson 7's help desk.
    - **A release is more than code:** the code, the instructions, the model's id and the version of the search index, under one name.
    - **A shadow run:** the new release answers the same production messages, and nothing it writes takes effect. Its reply is not sent; its tools run dry: reads work, and `propose_refund`, `hand_over` and the notes tool record what they would have done in a table of the shadow's own. The lesson says what this doubles: every shadowed message is a second set of model calls against the same rate limit, so the shadow takes a share of the traffic, set first.
    - **A canary:** a setting sends a share of the customers to the new release (Google's SRE workbook defines canarying as "a partial and time-limited deployment of a change in a service and its evaluation", compared against a control). The same customer always gets the same release.
    - **A stop rule written first,** on Lesson 6's signals, and a way back that needs no new build. The lesson says how little a small canary shows: with a few dozen messages, the rule can catch a release that fails often, and it cannot catch one that is slightly worse.
    - **What an experiment with users needs:** one section. Anthropic's article on evals says that A/B testing is slow, needs enough traffic, and says little about why a number moved.
- **Check:** on simulated traffic, two changes go through the test gate, the shadow run and the canary. One is a change of model (to the larger model of Module 2, Lesson 9's table). The other is a bad change made on purpose that the test gate does not catch (to find in the build; if the tests catch every bad change we can make, the lesson says so and plants the fault in the index instead). A no-model test runs a shadow over stored messages and compares the product's tables before and after: nothing changed. The lesson reports where each change was stopped or passed, how many simulated customers got the bad release before the stop, and how long the way back took.
- **Reader can:** name and version a release of an AI feature, try it on production's messages without any effect, release it to a share of users, and stop it by a rule.
- **Owns:** what a release of an AI feature contains; a shadow run and its side effects; a canary with a control and a stop rule, and what its size can show; rolling back; a setting that switches a model or instructions (feature flag); what an experiment with real users needs.
- **Leaves out:** the threshold for results that vary, and choosing a model by results, time and tokens (Module 2, Lesson 9).
- **Ends the module and the course:** the help desk runs as a service, with its data protected, its faults visible and its changes released in steps. One paragraph names what the course did not cover (section 4).

## 4. What Module 4 does not cover

- A real cloud account, Kubernetes, and scaling to many servers: named, not built (open question 2).
- Web pages and a chat screen: not built. Streaming is open question 5. 26% of the 54 postings name frontend or full-stack work.
- The full OAuth flow for an MCP server: read, not built.
- Law and compliance for personal data: one sentence in Lesson 5.
- Training or fine-tuning a model, classic machine learning, voice: not covered in the course.

## 5. The example

- **The help desk stays.** We found no strong reason against it, and Module 4 gains from it: the reader deploys a product whose tests, limits and failures they already know. Its limit here: it has no real customers. Traffic is played by a script, and "real customer data" is made-up data. Each lesson says so once.
- **Which runtime is deployed** follows Module 3 (its section 4; open question 3 here).
- **The server** is the reader's own computer running containers (open question 2).

## 6. Sources

Opened on 19 December 2026. "Summary" means that the passage came from a tool's summary of a long page and must be read again in full at the draft.

| Source | What it supports | Lesson | Checked |
|---|---|---|---|
| [Job-posting findings](../research/2026-12-ai-engineer-jobs/findings.md) and `tables.txt` | Every percentage in this file | all | Read in full |
| Agent SDK, [Hosting](https://code.claude.com/docs/en/agent-sdk/hosting) | "A long-lived process tied to local state"; the `claude` subprocess; a sandboxed container; state on local disk; the key from a secret manager or a proxy; "put authentication at a gateway in front of the agent container"; OpenTelemetry | 1, 2, 4, 6 | Page read |
| Agent SDK, [Secure deployment](https://code.claude.com/docs/en/agent-sdk/secure-deployment) | Least privilege; a hardened container; the proxy that adds credentials outside the agent's boundary | 1 | Page read |
| Agent SDK, [Overview](https://code.claude.com/docs/en/agent-sdk/overview) | Products may not offer the claude.ai login | 1 | Quote found |
| Claude docs, [Developer API keys](https://platform.claude.com/docs/en/manage-claude/api-keys) and [Workspaces](https://platform.claude.com/docs/en/manage-claude/workspaces) | "Store API keys in a secrets manager, rotate them on a schedule"; keys "scoped to one workspace or to the organization". That the page recommends one workspace for each environment came from a summary | 1, 3 | Quotes found; one point by summary |
| The Twelve-Factor App, [Config](https://12factor.net/config) and [Dev/prod parity](https://12factor.net/dev-prod-parity) | "Stores config in environment variables"; "Keep development, staging, and production as similar as possible" | 1, 3 | Short quotes |
| Claude docs, [Errors](https://platform.claude.com/docs/en/api/errors) and [Rate limits](https://platform.claude.com/docs/en/api/rate-limits) | 429 `rate_limit_error`, 529 `overloaded_error`, 500 with `x-should-retry`; `retry-after`; limits in requests and tokens per minute; limits for a workspace | 2, 7 | Passages found |
| Module 2, [Lesson 1](../../docs/building-ai-features/01-calling-a-model.md), section on failed calls | The SDK's runtime retries "up to 10 times with exponential backoff" (quoted there from Claude Code's error reference) | 2 | Read in the published lesson; the reference was not opened again. What the API's client library retries was not read |
| Stripe, [Idempotent requests](https://docs.stripe.com/api/idempotent_requests) | "Safely retrying requests without accidentally performing the same operation twice" | 2 | Quote found |
| OWASP, [LLM10:2025 Unbounded Consumption](https://genai.owasp.org/llmrisk/llm102025-unbounded-consumption/), and the [2025 list](https://genai.owasp.org/llm-top-10/) | "Apply rate limiting and user quotas"; LLM02: "Limit access to sensitive data based on the principle of least privilege"; LLM08: "permission-aware vector and embedding stores". A 2026 list is linked there and was not read | 2, 4, 5 | Short quotes |
| Claude docs, [Streaming](https://platform.claude.com/docs/en/build-with-claude/streaming) | `"stream": true`, server-sent events | 2 | Quote found |
| Langfuse, [Environments](https://langfuse.com/docs/observability/features/environments) | `LANGFUSE_TRACING_ENVIRONMENT`; the default `default`; names may not start with `langfuse`; "while using the same project". The page does not say whether an environment limits access; its FAQ was not read | 3 | Short quotes |
| Langfuse, [LLM-as-a-Judge](https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge), [Releases and versioning](https://langfuse.com/docs/observability/features/releases-and-versioning) | The environment `langfuse-llm-as-a-judge`; evaluators on production traffic with filters and sampling; `release` | 3, 6, 7 | Short quotes |
| MCP, specification 2026-07-28: [authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http), [tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) | Authorization is optional, for HTTP transports, based on a draft of OAuth 2.1; servers must validate the `Origin` header and "implement proper access controls" | 4 | Quotes found |
| Agent SDK, [MCP](https://code.claude.com/docs/en/agent-sdk/mcp) | For HTTP servers, "pass authentication headers directly in the server configuration" | 4 | Quote found |
| Langfuse, [Masking](https://langfuse.com/docs/observability/features/masking), [Data deletion](https://langfuse.com/docs/administration/data-deletion), [Data retention](https://langfuse.com/docs/administration/data-retention) | Masking "before trace data leaves your application"; trace deletion is not immediate; traces expire per project, dataset items do not | 5 | Short quotes |
| Claude docs, [API and data retention](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) | What the API keeps of prompts and outputs. The exceptions came from a summary | 5 | One quote; rest by summary |
| Google, SRE book, [Monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) and [Service level objectives](https://sre.google/sre-book/service-level-objectives/) | The four golden signals; SLI and SLO | 6 | Short quotes |
| Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (9 January 2026) | Production monitoring, user feedback, A/B testing and transcript review beside automated evals, each with its limits | 6, 7 | Quotes found |
| Langfuse, [Sampling](https://langfuse.com/docs/observability/features/sampling), [User feedback](https://langfuse.com/docs/observability/features/user-feedback), [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets) | Sampling is per trace; feedback "captured as scores"; a dataset item from a production trace | 6 | Short quotes |
| Agent SDK, [Observability](https://code.claude.com/docs/en/agent-sdk/observability); OpenTelemetry, [GenAI conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) | Metrics, log events and traces; "Tracing is in beta"; content "is not recorded by default". The conventions page says they have moved to another repository, which was not read | 6 | Quotes found; the new repository not read |
| Claude docs, [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | `cache_read_input_tokens` | 6 | Quote found |
| Google, SRE workbook, [Canarying releases](https://sre.google/workbook/canarying-releases/) | The definition of canarying; the canary and the control | 7 | Short quotes |
| Pete Hodgson, [Feature toggles](https://martinfowler.com/articles/feature-toggles.html) (martinfowler.com) | Release toggles, ops toggles and kill switches. Its date was not confirmed | 7 | Short quotes |

Not read yet, and needed before a draft: pgvector's own documentation (Lessons 2 and 4), and Langfuse's FAQ on environments (Lesson 3).

## 7. Risks

1. **No real users and no real data.** Every check runs on simulated traffic. The lessons can show the method and whether a planted fault is noticed; they cannot show what real customers write.
2. **Much of the module is ordinary backend work.** That is what the postings ask for most (83%), but each lesson must keep to what an AI feature changes: answers that take long, results that vary, a model that reads untrusted text, and quality that no error code reports.
3. **Module 3 is not built.** Lessons 1, 2 and 4 depend on it.
4. **Tools change.** The Langfuse, MCP and Agent SDK pages were read on one day. Which MCP revision each program speaks must be recorded in the build (Module 3, risk 5), and matters more over HTTP.
5. **A planted fault may be caught too easily or not at all.** The drills report what happened, and the predictions are written first.
6. **Seven lessons with much to install** (Docker, Postgres, a token for the server): each lesson's setup must stay smaller than the lesson.

## 8. Lines to change on approval

One change, made together with moving the contracts. Line numbers are those of 19 December 2026.

| File | Line | Now | Change |
|---|---|---|---|
| `editorial/CURRICULUM.md` | 135 | Lesson 1: "hosting is Module 4" | Add the lesson number |
| `editorial/CURRICULUM.md` | 258 | Lesson 8 leaves out "permissions for company data (Module 4)" | "(Module 4, Lesson 4)" |
| `editorial/CURRICULUM.md` | 269 | Tests that need a model run on the reader's computer, with the reasons | Add: Module 4, Lesson 3 runs them in GitHub Actions with a key of the eval environment. Lesson 9's reasons stay true for Module 2 |
| `editorial/CURRICULUM.md` | 274, 275 | Lesson 9 points to Module 4 for an API key, a server, real customer data and rollout | Add the lesson numbers; the key is first used in Module 3, Lesson 5, if that is approved |
| `editorial/CURRICULUM.md` | 299 | Row "Eval tools (Langfuse)" | Add: environments, and a release name on traces: M4 L3 · an evaluator on a sample of production traces: M4 L6 |
| `editorial/CURRICULUM.md` | 300 | Row "Traces" | Add: masking, expiry and deletion: M4 L5 · sampling, and a trace as OpenTelemetry spans: M4 L6 |
| `editorial/CURRICULUM.md` | 296 | Row "Tests (Module 2)" | Add: tests with a model as a gate in CI: M4 L3 · a production trace as a dataset item, across environments: M4 L6 |
| `editorial/CURRICULUM.md` | 302 | Row "Tokens and cost (Module 2)" | Add: a limit per customer: M4 L2 · the share of cached tokens as a signal: M4 L6 |
| `editorial/CURRICULUM.md` | 303 | Row "A person in the loop" | Add: a colleague's assistant proposes through the MCP server, with the same approval: M4 L4 |
| `editorial/CURRICULUM.md` | 304 | Row "MCP" | Add: over HTTP, with the caller checked: M4 L4 |
| `editorial/CURRICULUM.md` | new rows | | "Customer data": which data may go into a request, a trace, a log or a reply: M2 L8 · who is asking, and reads scoped to the caller: M4 L4 · a list of allowed fields, masking, a scan, expiry and deletion: M4 L5. "The record of what the help desk did": how it is written: M2 L8 · as evidence: M2 L9 · stored in the shared database: M4 L2 |
| `editorial/CURRICULUM.md` | 339 | Open topic "Sandboxes for a product's agent" | Home: Module 4, Lesson 1 |
| `editorial/CURRICULUM.md` | 340 | Open topic "Durable agent state" | Home: Module 4, Lesson 2. Count again first (2 of 100 there, 3 of 54 in the findings) |
| `editorial/CURRICULUM.md` | 308 | Recurring example | Add Module 4 |
| `editorial/drafts/m2-lesson-8-plan.md` | 189, 208 | "permissions for company data (Module 4)"; "hosting; a sandbox for the runtime: Module 4" | Add the lesson numbers. No change of content |
| `editorial/drafts/m2-lesson-9-plan.md` | 139, 141, 166, 221 | The paragraph on what changes in a product, pointing to Module 4 | Keep. Check its list against this module's lessons: an API key, a server, real customer data, a rollout in steps all have a lesson now |
| `editorial/RUNBOOK.md` | 84 | The recurring example per module | Add Modules 3 and 4 |
| `docs/index.md`, `README.md`, `mkdocs.yml` | module lists | | Only when the first lesson of Module 4 is published |

No published lesson needs a change for Module 4. Lessons 8 and 9 of Module 2 are not published yet; when they are, their sentences that name Module 4 should be checked against this table.

## 9. Open questions for the owner

Each answer names the contracts that change with it.

1. **Is the order right?** Service (1, 2), environments (3), the caller and the data (4, 5), observability (6), rollout (7). **Recommended:** yes. A canary needs signals to compare, so observability comes before rollout; real data needs a separate production, so environments come before the two data lessons.
2. **What is "a server" in this module?** **Recommended:** containers on the reader's own computer (the service, a worker, Postgres), so that every reader can run every check. A guide for one hosting provider can follow in the example's README, marked as tested or not tested. **Changes:** with a real host, Lesson 1's check needs an account, and every lesson's setup grows.
3. **Which runtime is deployed?** **Recommended:** the one that Module 3 carries on with (its open question 3; recommended there: the own loop). **Changes:** with the own loop, Lesson 1's container needs only outbound HTTPS, the SDK's needs are a table, and Lesson 2 reads what the API's client library retries. With the SDK, Lesson 1 builds the sandboxed container that its hosting page describes and may build the key proxy, Lesson 2 stores sessions through the SDK's `SessionStore`, and Lesson 6 can use the SDK's own OpenTelemetry export.
4. **The MCP server over HTTP: build, or only read?** Over stdio the caller is whoever started the server, so there is nothing to check; the independent reviewer asked for a build. **Recommended:** build it in Lesson 4, with a token checked on every request and the role in the token; read the full OAuth flow; and bring `propose_refund` back for the staff role, which is what backs the claim "approval by a person (11%)" in this module. **Changes if only read:** Lesson 4 loses the server build, its token tests and `propose_refund`; "a caller's role on an MCP server" leaves its "Owns"; the 11% leaves its job skills; Module 3, Lesson 8's "Read, not run" stays the course's only word on HTTP.
5. **Streaming: build, or only read?** The independent reviewer asked for a streaming endpoint with a test that cuts the connection, because frontend and full-stack work is named in 26% of the postings. The help desk answers by message, so nothing in it needs a stream. **Recommended:** one paragraph in Lesson 2, no build; a reader who needs it has the link. **Changes if built:** Lesson 2 gains a streaming endpoint for the colleague's side, a test that cuts the connection in the middle of an answer and checks that the work is neither lost nor done twice, and "streaming an answer" in its "Owns"; the lesson would then be the largest of the module and may need a split.
6. **One Langfuse project with environments, or one project for each environment?** **Recommended:** one project with environments in the lesson, because that is what the Langfuse page describes; the lesson says plainly that we found no statement that an environment limits access, and names a second project for teams that need that. To settle at the draft by reading Langfuse's FAQ. **Changes with two projects:** Lesson 3's build has two sets of Langfuse keys, and Lesson 6's "dataset item from a production trace" crosses projects, which must be tested.
7. **Seven lessons, or six?** The split of the data lesson was a reviewer's finding. **Recommended:** seven. **If six:** Lesson 5 becomes a section of Lesson 4 without deletion and expiry, which then are named only.
8. **An eighth lesson for an incident from start to finish?** **Recommended:** no. The drills in Lessons 6 and 7 are the incident practice.
9. **The title.** **Recommended:** "Running it for real users". The course plan's "Shipping AI in a company" is the other candidate.
10. **Experiments with real users (A/B tests).** **Recommended:** one section in Lesson 7 and nothing built: simulated customers cannot show what such an experiment is for.
