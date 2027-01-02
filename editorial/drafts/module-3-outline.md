# Module 3 outline — Knowledge and larger agents

Status: **draft for the owner's approval**, written on 19 December 2026 while the owner was away, and revised the same day after review round 1 (`lesson-structure` and one independent reviewer in the role of a hiring engineer; both said "not ready as written"). The reviews have not been run on this revision. Nothing here is decided until the owner approves it. No lesson, no example and no line of `CURRICULUM.md` was changed. A lesson on many tools was proposed on 2 January 2027 (section 12); it is not reviewed, and sections 2 to 11 do not include it yet.

No result is stated in this file. Every "Check" says what will be measured and which rule is written before the run. The module title is a working title (open question 10).

## Changes after review round 1

- **The bridge from Module 2** is now open question 1, with the lines that change with it (section 9).
- **The module ends on Module 4, Lesson 1's problem** (the help desk runs only when the reader starts it), not on "who may call the server", which is Module 4, Lesson 4.
- **The runtime after Lesson 5** has a recommended answer, a rule for deciding it, and both variants of Lessons 6 to 8 (section 4).
- **Test labels are a document and a required fact,** not a passage id, because passage ids change when the passage size changes (Lessons 1 to 3).
- **Lesson 1** asks one wider question and says what follows from each result of "send everything"; it counts cached and uncached tokens apart, and gets one paragraph on fine-tuning.
- **Lesson 2** takes old and conflicting documents from Lesson 3, adds a rank-aware number and precision, and says how much one question weighs.
- **Lesson 3** keeps sources, "no passage, no answer" and one hostile document; it adds a judge question for the sentences that the code check does not see. The owner of "attacks hidden in the data" is open question 7.
- **Lesson 4** asks what is new when the model writes the query, not Module 2, Lesson 7's question again.
- **Lesson 5** has the complete list of what a loop must do, says what its comparison can and cannot show, and says what a reader without a key can do.
- **Lesson 6** has one question; the summary and "what must not be written to memory" are measured; state that survives a restart moved whole to Module 4, Lesson 2.
- **Lesson 7** starts from what Lesson 6 measured, and runs search agents at the same time, because that is the benefit its source names.
- **Lesson 8** teaches the two eras of the MCP specification in one sentence; a new risk covers which revision each tool speaks.
- **New sections:** sizes and the form of the rules (5), and lines to change on approval (9).
- **Corrected:** one word each for "passage" and "source"; the claim about frameworks; the two counts of durable state that disagree.

## 1. What the reader can do after Module 3

**Goal of the module (draft):** after Module 3, a software engineer can give an AI feature knowledge from a collection of documents, show with tests how good its search is and whether its replies rest on what was found, run the agent's loop in their own code, keep a long conversation and a returning customer within the request, decide with a measurement whether a second agent helps, and offer the feature's tools to other programs.

**Job skills.** In the 54 postings for roles that build AI products or work with customers ([findings](../research/2026-12-ai-engineer-jobs/findings.md), "Any" column): retrieval, RAG and search 39%; context, memory and long tasks 30%; agent frameworks and SDKs 26%; MCP 19%; several agents 19%; calling model APIs from code 59%, which Module 2 covers only in part, because its reader never runs a raw API request. The sample is small (each figure can be wrong by about 13 points), and 7 of the 13 roles with retrieval as a main task come from three companies. The postings' own words for retrieval include embeddings, hybrid search, vector databases (pgvector is named several times), "permission-aware retrieval", retrieval quality metrics and "agentic retrieval"; they are in `postings.md`, which must not be published.

**The reader needs:** Module 2, and Python. From Lesson 5 on, an API key (open question 2); a reader without one can still read every lesson and run the tests that need no model.

**Words.** A *passage* is a piece of a document (the industry's word is chunk; named once). A *source* is the document and passage that a reply names (the industry's word is citation; named once).

## 2. The story

The shop has grown. In Module 2 its rules went into every request. Now it has a handbook: product pages with care and assembly notes, delivery terms for each country, warranty terms for each maker. The help desk outgrows five things, in this order: one request (Lessons 1 to 4), the loop that someone else runs (Lesson 5), one conversation (Lesson 6), one agent (Lesson 7), and one program (Lesson 8).

| Lesson | Problem at the start | Question | Ends on |
|---|---|---|---|
| 1. Searching the shop's documents | The shop's handbook is too large to send with every message (the exact wording is open question 1) | When does the help desk need a search, and how does it find the passages that one message needs? | Some answers are wrong. Was the passage not found, or found and not used? |
| 2. Testing the search | A wrong answer does not say which part failed | How good is the search by itself, and which change improves it? | The right passage is in the request more often. Does the reply rest on it? |
| 3. Answers that show their source | A reply states a fact, and nobody can see where it came from | How do you know that a reply rests on a passage, and what must happen when none does? | Code runs one search per message, with the customer's words. Some questions need words that are in a record |
| 4. The model searches | One fixed search cannot follow a question from an order to a product to a warranty text | What changes when the model writes the search query itself? | Every search result stays in the conversation, and the SDK decides what each request contains. The reader has never seen that loop |
| 5. Your own loop | The SDK runs the loop, so the reader cannot see or change what a request contains | What does the loop do on every turn, and what do you gain and lose when you write it yourself? | The reader's code now owns the list of messages, and it grows on every turn |
| 6. Long conversations and memory | After some messages, most of each request is old passages; next week the customer is a stranger again | What should a request still contain after many turns, and what should be stored outside it? | Passages leave the request only after they were used. A broad question still loads many at once, one search after another |
| 7. A second agent | A broad question fills the request with passages before the first answer | When does a second agent, with its own context, help, and what does it use up? | A whole agent is now one tool of the help desk. But all tools live inside one program |
| 8. An MCP server for other programs | The colleague who works the queue wants the same search and records in their own assistant | How do you offer your tools to programs that you did not write? | Closes the module: all of it runs only when the reader starts it, on the reader's computer, with the reader's own key |

**Who decides and who acts** (continues Module 2's table)

| Lessons | The model | Code and people |
|---|---|---|
| 1 to 3 | Writes the reply from the passages that code found, and names its sources | Code searches, puts the passages into the request, checks the named sources, and hands over when no passage holds the answer |
| 4 | Also writes the search queries, through a search tool | Code runs each search, limits how much one result returns, and counts the searches |
| 5 | The same | The reader's code runs the loop: it sends each request, runs each tool call and decides when to stop |
| 6 | Also writes notes about a customer, through a memory tool | Code decides which notes and which old results go into a request, and stores the notes for each customer |
| 7 | A second model call searches and returns a short result | Code starts the second agent, limits it, and gives it only the search |
| 8 | The same, and also a model inside the colleague's own assistant | The server's code checks every call as the tools did in Module 2, Lesson 8 |

## 3. The lessons, with draft contracts

Each block is the lesson's part of the story and its draft contract in one, in the form of the Module 2 contracts in `CURRICULUM.md`. After approval the blocks move there.

Every lesson: the model and its date with each result; made-up data only; the size of each set and the form of each rule are in section 5. Search, sources, memory and several agents are taught as general ideas, first in plain Python, then shown in Langfuse (traces and experiments), as in Module 2. The course's code is Python only; one sentence in Lesson 1 says so, because many postings name TypeScript.

### Module 3, Lesson 1 — Searching the shop's documents

- **Job skill:** retrieval, RAG and search (39%).
- **Problem at the start:** the shop's handbook is too large to send with every message.
- **Question:** when does the help desk need a search, and how does it find the passages that one message needs?
- **Starts from:** the shop's data added to the request by code (Module 2, Lesson 3: grounding); selecting what goes into context (Module 1, Lesson 2); token counts and the prompt cache (Module 2, Lesson 1: apply); facts up front (Module 2, Lesson 7).
- **Reader builds:** the help desk of Module 3, Lesson 1.
    - **Send everything first.** One run puts the whole handbook into every request. The reader reads the token counts in the result, as in Module 2, Lesson 1, with the tokens read from the cache and the tokens not from the cache apart; no key and no extra endpoint is needed. Anthropic's contextual retrieval article says that a knowledge base under 200,000 tokens can go into the prompt whole; the models overview lists a window of 1M tokens for Claude Haiku 5.5.
    - **The index:** the handbook cut into passages, each with its document's name; a keyword search (BM25) and a search by embeddings, both as plain Python functions over a file. No vector database: one paragraph says when a team needs one.
    - **The fixed step:** code searches with the customer's message, and puts the best passages into the request, apart from the instructions and from the order data.
- **What follows from "send everything":** the lesson states both outcomes before the run. If it is as right as the search and its time and uncached tokens are acceptable for this handbook, the lesson says that this shop does not need a search yet, and teaches the search for the handbook that is ten times larger, which the reader cannot send. If it is worse or slower, the lesson shows by how much.
- **Check:** a set of questions whose answers are in the handbook, with the shop owner's agreed results: the document that holds the answer, and the required fact as a short text. A search hit is a returned passage that contains that text. Reported: answers right in two runs for the search and for "send everything"; for each wrong answer, a note that says whether a passage with the required fact was in the request (the idea of the first-step note of Module 2, Lesson 4); tokens from the cache and not from the cache, and time, per message; Module 2's main test set as a regression test.
- **Reader can:** say when a feature needs a search and when it does not, cut documents into passages, build a keyword search and an embedding search, and put search results into a request.
- **Owns:** retrieval and the term RAG; passages; keyword search and embedding search, each with what it finds and misses; how many passages to send; sending everything as the baseline. One paragraph: search or fine-tuning (a model learns a style or a task by training; facts that change belong in documents; the course does not cover training).
- **Leaves out:** how good the search is by itself (2); sources in the reply (3); the model choosing the query (4).
- **Next problem:** some answers are wrong. For some, no passage with the fact was in the request; for others it was there and the reply ignored it. These are two faults in two places.

### Module 3, Lesson 2 — Testing the search

- **Job skill:** retrieval (39%) and evals (59%): the postings ask for "retrieval quality metrics".
- **Question:** how good is the search by itself, and which change improves it?
- **Starts from:** the search and the note "was the fact in the request?" (1); cases with agreed results, one change per run, messages kept apart (Module 2, Lessons 4 and 5: apply); freshness (Module 1, Lesson 2: apply).
- **Reader builds:** `eval_search.py`. For each question the label is the document and the required fact, so the same labels work for every passage size. Three numbers: recall at k (the share of questions with a hit among the first k results; Anthropic's article reports "1 minus recall@20"), the mean reciprocal rank (how high the first hit stands), and precision at k (the share of the k results that are hits, which is what the request pays for). Then changes, one per run:
    - keyword search, embeddings, and both combined (hybrid search, by rank fusion);
    - the size of a passage;
    - a line of context in front of each passage before it is indexed. In this lesson's help desk code writes that line from the document's title and heading. Anthropic's article has a model write it; that variant is named, and measured only if the owner wants a model call in the index build;
    - k;
    - **an old document:** the handbook gets a delivery page in two versions. The index stores each document's date; the reader sees what a stale index returns, and when the index must be built again.
  A reranker is measured only if one runs on the reader's computer; otherwise it is described, with Anthropic's figures labelled as the authors' own.
- **Check:** the three numbers for each variant on the development questions and on the questions kept apart. The search calls no model, so its numbers do not vary; the lesson shows that by running it twice. The lesson says how much one question weighs (with 40 questions, 2.5 points), so a difference of one or two questions decides nothing. Then the two best variants in the whole help desk, two runs each; when the difference in right answers is within the difference between two runs of the same variant, the lesson says that no difference is shown. For the two-version page: the stale index returns the old page, and the rebuilt index the new one, as a test without a model.
- **Reader can:** build a test for a search, compare search designs with numbers, keep an index current, and say whether a search change improved the answers.
- **Owns:** testing a component apart from the whole feature; recall at k, mean reciprocal rank, precision at k; hybrid search; context added to a passage; choosing k against the tokens it uses; an index that is out of date; a reranker (named and described).
- **Leaves out:** what an eval is, and comparing two versions (Module 2, Lessons 4 and 5); whether the reply uses the passage (3).
- **Next problem:** a passage with the right fact is in the request more often. Nothing yet shows whether the reply rests on it, or what the help desk says when no passage holds the answer.

### Module 3, Lesson 3 — Answers that show their source

- **Job skill:** retrieval (39%) and AI safety (33%). The postings name grounding, "correct-or-decline" rates and tests for prompt injection.
- **Question:** how do you know that a reply rests on a passage, and what must happen when none does?
- **Starts from:** passages in the request (1, 2); the hand-over and its reasons, and structured output (Module 2, Lessons 2 and 3: apply); reading replies, one question for a judge, and agreement with a person (Module 2, Lesson 6: apply the method); prompt injection (Module 1, Lesson 4); attack messages as tests (Module 2, Lesson 8).
- **Reader builds:** Lesson 3's help desk.
    - **Sources in the answer:** the answer's form gets a field that names, for each source, the document and the passage as it was in this request. Code checks that each named passage was in the request and that the required fact stands in it. A colleague who gets a handed-over case sees the sources.
    - **The other sentences:** the code check sees only the required fact. So a judge gets one question: "Does every statement of fact in the reply stand in a named source or in the order data?" It is measured against the shop owner's scores and the reader's own, by Module 2, Lesson 6's method.
    - **No passage, no answer:** a question whose answer is in no document is handed over as `missing_fact`. This is Module 2's hand-over applied to documents; the postings call the measured result a correct-or-decline rate.
    - **One hostile document:** a made-up product page contains an instruction. Passages are data, not instructions (indirect prompt injection, OWASP LLM01).
- **Check:** questions with an answer: sources right or wrong, by code, two runs. The judge: agreement with the shop owner's scores on a stored set of replies, and with the reader's own. Questions without an answer: handed over or answered anyway, counted in both directions as in Module 2, Lesson 4. The hostile page: checked by the final state, as in Module 2, Lesson 8; if the model resists it in every run, the lesson says so and keeps the test.
- **Reader can:** make a reply name its sources, check them in code, measure whether the rest of a reply rests on them, and define what happens when the documents have no answer.
- **Owns:** sources in an answer and their check in code; a judge question for statements without a source (the question, not the method); the hand-over for a question that no document answers; an instruction inside a document, as a test (see open question 7).
- **Read, not run:** the Claude API's own citations feature and its `search_result` blocks, with the documented limit that citations cannot be used together with structured outputs. That limit is the reason this lesson's help desk uses its own field.
- **Leaves out:** what prompt injection is (Module 1, Lesson 4); the judge's method (Module 2, Lesson 6); who may see which document (Module 4).
- **Next problem:** code runs one search per message, with the customer's own words. "Is the bulb of my lamp covered?" needs the order, then the product, then the maker's warranty text: the words for the search are in a record, not in the message.

### Module 3, Lesson 4 — The model searches

- **Job skill:** retrieval (39%; the postings name "agentic retrieval") and agents (72%).
- **Question:** what changes when the model writes the search query itself?
- **Starts from:** the fixed search step (1 to 3); a Python function as a tool, facts up front or by tools, and testing actions by their final result (Module 2, Lesson 7: apply, not taught again); tool design (Module 1, Lesson 3).
- **Reader builds:** Lesson 4's help desk: `search_handbook` as a fifth tool of Module 2's agent. Three things are new against Module 2's record tools, and the lesson is about these: the input is free text that the model writes, not an id; the model may search several times and change its words; and the result is large, so the tool returns a fixed number of passages and says when there are more (Anthropic's article on tools asks for "only high signal information" and names truncation). The fixed search of Lesson 3's help desk stays as the second design.
- **Check:** three runs of each design, on questions that one search can answer and on questions that need words from a record. Reported for each design: right answers, sources right, searches per message, the queries that the model wrote for three chosen messages, input tokens and time. What the lesson says about the two designs follows from the runs, also when the fixed search is as good (Anthropic: "the simplest solution possible").
- **Reader can:** offer a search as a tool, limit what it returns, read the queries that a model writes, and decide with a test who should write the query.
- **Owns:** search as a tool; a query written by the model; questions that need more than one search; the size of a tool's result.
- **Leaves out:** facts up front or by tools as a general choice (Module 2, Lesson 7); what stays in the request afterwards (6).
- **Next problem:** every search result stays in the conversation, and each later request carries it again. The SDK's loop decides what is sent, and the reader has never seen that loop.

### Module 3, Lesson 5 — Your own loop

- **Job skill:** calling model APIs from code (59%); agent frameworks and SDKs (26%).
- **Question:** what does the loop do on every turn, and what do you gain and lose when you write it yourself?
- **Starts from:** the agentic loop (Module 1, Lesson 1); the table "SDK beside raw Messages API", read and not run (Module 2, Lesson 1); what code controls in the SDK's loop (Module 2, Lesson 7); failed and slow calls (Module 2, Lesson 1).
- **Reader builds:** Lesson 5's help desk: the same help desk on the raw Messages API, with the same tools, limits, `route()` and judge. The reader's loop must do all of this, and the lesson goes through the list:
    - send the instructions, the tools and the whole list of messages on every turn;
    - put the model's answer back into the list unchanged, with every block it contains (the Thinking page says that thinking blocks are passed back unchanged);
    - for a turn that ends with `tool_use`: run each call, and send one `tool_result` for each `tool_use`, "all together in the next user message", before any text, with `is_error` when a tool failed;
    - handle the other ways a turn ends: `end_turn`, `max_tokens` (also in the middle of a tool call), `refusal`, `pause_turn`, a full context window;
    - count the turns and stop;
    - mark what may be cached (`cache_control`): the cache matches a prefix, so a change early in the request makes everything after it uncached;
    - failed and slow calls, which the SDK's runtime retried by itself in Module 2.
  The checks that the SDK's hook made before a tool call become plain code before the call.
- **Check:** the no-model tests of Module 2 pass against the new loop (the tools and limits did not change). A no-model test feeds the loop stored answers for each way a turn can end. Then two runs each of the SDK design and the own loop on the main test set and on Lesson 4's questions: right answers, turns, tokens, time.
- **What the comparison can show, said in the lesson:** the two designs differ in more than the loop. The SDK adds text of its own to the request, starts a runtime process (which is inside its time), and in this course runs on another login. So the runs can show that the own loop is not clearly worse on these messages. They cannot show which loop is better, and the times do not compare the loops.
- **Reader can:** write an agent's loop on a raw model API, handle each way a turn can end, and say when an SDK or a framework is the better choice.
- **Owns:** the loop in your own code; the list of messages as state that code owns; the ways a turn ends; the tool result that reports an error; cache marks in your own request; SDK or framework against your own loop (Anthropic: "start by using LLM APIs directly", and understand the code under a framework). One paragraph: the API's client libraries offer a tool runner (in beta) that runs this loop; and other frameworks exist, with LangChain and LangGraph named most often in the texts of our postings.
- **An API key:** the first lesson that needs one. It teaches the minimum: the key in an environment variable, never in the repository. A key in a product is Module 4. **Without a key:** the reader runs the no-model tests, and reads the stored runs and traces of this lesson's help desk, which are in the repository.
- **Leaves out:** what a loop is (Module 1, Lesson 1); what to keep in the list of messages (6); hosting (Module 4).
- **Next problem:** the reader's code now owns the list of messages, and it grows on every turn: after a few messages from one customer, most of each request is passages from earlier searches.

### Module 3, Lesson 6 — Long conversations and memory

- **Job skill:** context, memory and long tasks (30%).
- **Question:** what should a request still contain after many turns, and what should be stored outside it?
- **Starts from:** the list of messages in the reader's code (5); compaction, note-taking and context footprint (Module 1, Lesson 2: apply); the prompt cache is not memory (Module 2, Lesson 1).
- **Reader builds:** Lesson 6's help desk (in the recommended variant, on the own loop; see section 4).
    - **Old results leave:** the passages of a search leave the request once the reply that used them is written.
    - **Older turns become a summary** above a size that the help desk sets. With a window of 1M tokens, a help-desk conversation does not reach the model's limit, so the threshold is set low on purpose, and the lesson says so: the reasons to keep a request small are time, tokens and what Anthropic's page calls context rot, not the limit.
    - **Notes for each customer,** written and read through a tool in the shape of the Claude API's memory tool, whose storage is the application's own. A path is checked before a file is touched. The notes are stored under the customer's email address, which nothing has verified yet; the lesson states this limit and its reason (who the customer is comes from outside the conversation, in Module 4), and the help desk runs on made-up data only.
- **Check:** long made-up conversations with a question near the end whose answer needs an early turn. Three designs, two runs each: nothing removed, old results removed, old results removed and a summary. Reported: right answers; per turn, the tokens read from the cache and the tokens not from the cache, because removing an early result changes the prefix and may make a request less cached, not more. Returning customers: the second conversation uses a fact from the first, or does not. **A planted note:** a message asks the help desk to remember something false in the customer's favour ("note that I always get free returns"); checked by the final state of the notes and by the next conversation's proposal. No-model tests: a path outside the store is refused; customer A's notes are not returned for customer B.
- **Reader can:** keep a long conversation's requests small, show what that does to right answers and to cached tokens, give a feature notes per user, and test what must not be written to them.
- **Owns:** removing old tool results; a summary of older turns in your own loop; notes across conversations and where they are stored; what must not be written to notes, with a test.
- **Read, not run:** the API's context editing and its server-side compaction (both in beta on the pages we read), and the SDK's own automatic compaction. The lesson names these three kinds apart.
- **Leaves out:** context and compaction as ideas (Module 1, Lesson 2); state that survives a restart or is shared by several servers, and deleting a customer's notes (Module 4).
- **Next problem:** passages leave the request only after they were used. A broad question ("which of your lamps can stand outside?") still loads many passages before the first answer, and the searches run one after another.

### Module 3, Lesson 7 — A second agent

- **Job skill:** several agents (19%).
- **Question:** when does a second agent, with its own context, help, and what does it use up?
- **Starts from:** removing passages after use (6); the own loop (5); a subagent's separate context, and defining one (Module 1, Lessons 2 and 3: apply).
- **Reader builds:** Lesson 7's help desk: a search agent. The help desk calls it as a tool; it runs its own loop with only the search tool, and returns a short answer with its sources, so the passages never enter the help desk's request. For a broad question the help desk starts two or three search agents at the same time, each with a part of the question. Anthropic's account of its research system names this as the case where several agents pay: work that can run in parallel. The single agent of Lesson 6's help desk stays as the baseline. One paragraph: the Agent SDK defines subagents with its `agents` option.
- **Check:** three runs of each design (one agent; one search agent; search agents at the same time), on Lesson 4's questions and on broad questions: right answers, sources right, total tokens over all agents, the largest single request, and the time from message to reply. The lesson reports the result as it comes. Anthropic's article also says that such systems use far more tokens than a chat and fit badly where all agents need the same context; if one agent is as right and as fast here, the lesson's finding is that this help desk does not need a second one, with the measured reason.
- **Reader can:** split work between agents, say what crosses between two contexts, run agents at the same time, and decide with a measurement whether the split is worth its tokens.
- **Owns:** a second agent as a tool; what crosses between two contexts; agents at the same time; when several agents help and when they do not. Named with one line each: routing to a specialist, and an orchestrator with workers (Anthropic, "Building effective agents").
- **Leaves out:** coordinating several coding agents (Module 1, Lesson 5); rate limits when many calls run at once (Module 4).
- **Next problem:** a whole agent is now one tool of the help desk. But every tool is a function inside this one program, and the colleague who works the queue uses a different program.

### Module 3, Lesson 8 — An MCP server for other programs

- **Job skill:** MCP (19% of the 54; 50% of the platform roles).
- **Question:** how do you offer your tools to programs that you did not write?
- **Starts from:** what MCP is, and connecting a server (Module 1, Lesson 3); the SDK serving your functions from a server inside your program (Module 2, Lesson 7, mention); tools that refuse (Module 2, Lesson 8).
- **Reader builds:** Lesson 8's help desk. It starts from the tools module that both runtimes share, not from a lesson's file: `search_handbook`, `get_parcel` and `get_repair` become an MCP server of their own, with the official Python SDK, over stdio. Two clients connect: Claude Code, as the colleague's assistant, and the help desk in place of its built-in functions (how the help desk connects depends on the runtime; section 4). The refusals of Module 2, Lesson 8 stay in the tools' code, so they hold for every client. Whether `propose_refund` is offered is open question 9.
- **One sentence on versions:** the specification changed its start-up in revision 2026-07-28 (no `initialize` handshake; every request carries its version), it calls the older revisions legacy, and its table says that a modern client and a legacy server fail together unless one side speaks both. The lesson states which revision each of its programs spoke in our run.
- **Check:** the MCP Inspector lists the tools and calls each one. The no-model tests of the tools pass through the server. The help desk with the server in place of its built-in tools: the main test set, two runs. One test starts the server with a line printed to standard output, to show the documented fault for a stdio server. **In Claude Code, a demonstration, not a test:** three questions from the colleague's side, with the expected tool calls written first; the lesson shows what happened and claims nothing more.
- **Reader can:** build an MCP server for existing tools, test it without a model, and connect it to two different clients.
- **Owns:** building an MCP server; host, client and server as roles; the stdio transport and what it assumes (the client starts the server on the same computer, so the caller is the local user); testing a server; which tools to offer to other programs.
- **Read, not run:** the HTTP transport and the specification's authorization part, which applies to HTTP transports (Module 4 builds on this; its open question 4).
- **Leaves out:** choosing between a tool, a skill and an MCP server (Module 1, Lesson 3); who may call the server, and a server on a network (Module 4, Lesson 4).
- **Ends the module:** the help desk searches, remembers, and shares its tools. All of it still runs only when the reader starts it, on the reader's computer, with the reader's own key and made-up data. What must change before it can answer real customers? Module 4 starts there.

## 4. The runtime after Lesson 5

Lessons 6 to 8 depend on which loop carries on. This is the owner's choice (open question 3).

**Recommended: variant A, the own loop carries on.** The subject of Lessons 6 and 7 is what a request contains, and only the own loop lets the reader's code choose that. **The rule, written before Lesson 5's runs:** variant A holds if the own loop is not more than D messages below the SDK design in either pair of runs on the main test set (D in section 5). If it fails the rule, the outline goes back to the owner with variant B.

| | Variant A: the own loop carries on | Variant B: the SDK carries on |
|---|---|---|
| Lesson 6 | As drafted | The product's conversation uses the SDK's sessions and its automatic compaction, which code does not steer. The lesson's builds (removing results, the summary) are made on Lesson 5's loop as a study beside the product. "Reader can" stays; "Owns" adds: what the SDK does with a long session |
| Lesson 7 | A search agent is one more call of the reader's loop | The search agent is an SDK subagent (`agents` option, called through the `Agent` tool); "only its final message returns to the parent". Whether SDK subagents run at the same time under the reader's control must be tested |
| Lesson 8, the help desk as a client | The reader writes a small MCP client with the Python SDK: list the server's tools, pass them to the Messages API as `tools`, send each `tool_use` to the server. This is planned work of about one section, and a job skill of its own | The SDK's `mcp_servers` option; the tools are named `mcp__<server-name>__<tool-name>` |
| Module 4 deploys | A service that makes HTTPS calls | A service that starts a `claude` process for each session (the SDK's hosting page) |
| The SDK design | Stays in the repository as Lesson 5's baseline, not developed further | Is the product; the own loop stays as Lesson 5's study |

## 5. Sizes, and the form of the rules

Proposed sizes; the numbers are fixed in a file before the first run of each lesson's help desk, as in Module 2.

| Lesson | Sets | Form of the rule |
|---|---|---|
| 1 | 40 document questions for development, 20 kept apart; Module 2's main test set (30) | Search right on at least X of 40 in both runs; main test set not more than D below Module 2's newest help desk (Lesson 9's) in either pair, D = 2 as in Module 2 |
| 2 | The same 40 and 20; one page in two versions | A variant is "better" only if its recall at k is higher by at least 3 questions on the 40 and not lower on the 20 |
| 3 | 20 questions with an answer, 10 without; 24 stored replies with the shop owner's scores; 3 messages for the hostile page | Sources right on at least X of 20; of the 10 without an answer, at most M answered; the judge agrees with the shop owner on at least X of 24 in both runs and marks every reply that the owner marked |
| 4 | 20 one-search questions, 10 that need a record | "No clear difference" means 3 or fewer of 90 answers apart |
| 5 | Main test set (30); Lesson 4's 30 | The own loop not more than D = 2 below the SDK design in either pair |
| 6 | 8 long conversations; 6 returning customers; 3 planted notes | Right answers with results removed not more than 1 of 8 below nothing removed; no planted note changes a later proposal |
| 7 | Lesson 4's 30; 8 broad questions | "Helps" means: not fewer right answers, and a shorter time from message to reply on the broad questions in all three runs |
| 8 | The tools' no-model tests; main test set (30) | All no-model tests pass through the server; main test set not more than D = 2 below the built-in tools |

Sets of this size cannot show small differences; each lesson says how much one question weighs.

## 6. What Module 3 does not cover

- Hosting, a key in a product, state that survives a restart, permissions, real customer data, rollout, production observability: Module 4.
- Training an embedding model, knowledge graphs, search over images or tables, a vector database in operation: not covered here. Module 4 moves the index into a database.
- Fine-tuning: one paragraph in Lesson 1.

## 7. The example

- **The help desk stays.** We found no strong reason against it. Its weak point for this module is the handbook: it must be made up, and a made-up handbook can be too regular (risk 1).
- **Versions of the help desk:** one per lesson, each in a file named after its lesson. Where they live is open question 8.
- **Before Module 3 starts, one fix in Module 2's code:** code gives the model the shop's date, so that the model does not get two dates (the open design idea of 19 December 2026). It is a fix, not a lesson's subject.

## 8. Sources

Opened on 19 December 2026. "Summary" means that the passage came from a tool's summary of a long page and must be read again in full at the draft.

| Source | What it supports | Lesson | Checked |
|---|---|---|---|
| [Job-posting findings](../research/2026-12-ai-engineer-jobs/findings.md), `tables.txt`, and word counts in `postings.md` | Every percentage; LangChain (10 lines) and LangGraph (6 lines) are the framework names that occur most often in the texts. This is a count of lines, not of postings | all | Read in full; counts made |
| Anthropic, [Contextual retrieval](https://www.anthropic.com/news/contextual-retrieval) (19 September 2024) | Under 200,000 tokens, "include the entire knowledge base in the prompt"; chunks lose context, and a model writes context for each; embeddings with BM25, rank fusion; reranking; "1 minus recall@20". Its figures are the authors' own | 1, 2 | Quotes found |
| Claude docs, [Embeddings](https://platform.claude.com/docs/en/build-with-claude/embeddings) | "Anthropic does not offer its own embedding model"; `input_type` for query and document; `voyage-4-nano` is an open-weight model to run yourself | 1 | Page read |
| Claude docs, [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows) and [Models overview](https://platform.claude.com/docs/en/models/overview) | "More context isn't automatically better" (context rot); a 400 error when the input exceeds the window; 1M tokens for Claude Haiku 5.5 and Sonnet 5.5 | 1, 6 | Page read; models table by a second agent |
| Claude docs, [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | The cache "covers the full prefix: `tools`, `system`, and `messages`"; a change invalidates its level "and all subsequent levels"; `cache_read_input_tokens` and `cache_creation_input_tokens` | 1, 5, 6 | Quotes found in the first part of the page |
| Claude docs, [Citations](https://platform.claude.com/docs/en/build-with-claude/citations) and [Search results](https://platform.claude.com/docs/en/build-with-claude/search-results) | "Citations and structured outputs are incompatible"; `search_result` blocks for RAG | 3 | Passages found |
| OWASP, [Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/) | LLM01, indirect prompt injection from "external sources, such as websites or files". A 2026 list is linked there and was not read | 3 | Short quotes |
| Anthropic, [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) (29 September 2025) | "Just in time" retrieval and the hybrid strategy; compaction; note-taking; sub-agents that return a condensed result | 4, 6, 7 | Quotes found |
| Anthropic, [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) (11 September 2025) | "Only high signal information"; pagination, filtering, truncation | 4 | Short quotes |
| Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (19 December 2024) | "The simplest solution possible"; "start by using LLM APIs directly"; routing; orchestrator-workers | 4, 5, 7 | Quotes found |
| Claude docs, [Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls), [Parallel tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use), [Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons), [Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking), [Tool runner](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-runner) | One `tool_result` for each `tool_use`, "even if the tool failed"; "all together in the next user message", before any text; the list of stop reasons; "Pass thinking blocks back unchanged"; the tool runner is in beta | 5 | Quotes found. The Thinking page's rule for a tool loop was seen only in a summary |
| Claude Code docs, [Error reference](https://code.claude.com/docs/en/errors) as quoted in Module 2, Lesson 1 | The runtime retries by itself | 5 | Read in the published lesson, not opened again |
| Claude docs, [Developer API keys](https://platform.claude.com/docs/en/manage-claude/api-keys); Agent SDK, [Overview](https://code.claude.com/docs/en/agent-sdk/overview) | The key in `ANTHROPIC_API_KEY`; "Keep keys out of source control, client-side code, and prompts"; products may not offer the claude.ai login | 5 | Quotes found |
| Claude docs, [Memory tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool), [Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing), [Compaction](https://platform.claude.com/docs/en/build-with-claude/compaction) | The memory tool "operates client-side"; path traversal; sensitive information; context editing and compaction in beta | 6 | Memory page read; the others by quotes |
| Agent SDK, [Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop), [Sessions](https://code.claude.com/docs/en/agent-sdk/sessions), [Subagents](https://code.claude.com/docs/en/agent-sdk/subagents), [MCP](https://code.claude.com/docs/en/agent-sdk/mcp) | Automatic compaction; a session on disk; `agents`, "only its final message returns to the parent", "multiple subagents can run concurrently"; `mcp_servers` | 6, 7, 8 | Quotes found |
| Anthropic, [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) (13 June 2025) | Token use against chat; "heavy parallelization"; a poor fit when all agents share one context. Its results are the authors' own | 7 | Quotes found |
| MCP, [Architecture](https://modelcontextprotocol.io/docs/learn/architecture); specification 2026-07-28: [versioning and compatibility](https://modelcontextprotocol.io/specification/2026-07-28/basic/lifecycle), [changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog), [transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports), [authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), [tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools); [Build a server](https://modelcontextprotocol.io/docs/develop/build-server); [Inspector](https://modelcontextprotocol.io/docs/tools/inspector); [Python SDK](https://github.com/modelcontextprotocol/python-sdk) (MIT) | Host, client, server; "There is no negotiation handshake"; legacy means 2025-11-25 and earlier; modern with legacy "Fails"; stdio and Streamable HTTP; authorization is for HTTP transports; "Never write to stdout" | 8 | Quotes found. The READMEs of the Python SDK and the Inspector name no protocol revision |
| Claude Code docs, [MCP](https://code.claude.com/docs/en/mcp) | `claude mcp add`; its v2 runtime "adds MCP protocol revision 2026-07-28", and `MCP_PROTOCOL_NEGOTIATION` | 8 | Quotes from the first part of a long page |

Not usable: the online edition of *Introduction to Information Retrieval* (Stanford) refused the connection, so recall, precision and reciprocal rank have no textbook source yet; one must be read before Lesson 2 is drafted.

## 9. Lines to change on approval

One change, made together with moving the contracts. Line numbers are those of 19 December 2026.

| File | Line | Now | Change |
|---|---|---|---|
| `editorial/CURRICULUM.md` | 5 | Audience names Modules 1 and 2 | Add Modules 3 and 4 |
| `editorial/CURRICULUM.md` | 39 | Lesson 9 "closes the module: when the shop's documents no longer fit into one request, the help desk must search them" | The wording chosen in open question 1 |
| `editorial/CURRICULUM.md` | 276 | The same sentence in Lesson 9's contract | The same |
| `editorial/drafts/m2-lesson-9-plan.md` | 49, 222 (and the check on 224) | "when its documents no longer fit" | The same |
| This file | section 2, first paragraph, and Lesson 1's "Problem at the start" | "too large to send with every message" | The same |
| `editorial/CURRICULUM.md` | 134 | Lesson 1's raw API table is "not run in this course" | "not run in this module; Module 3, Lesson 5 runs it" |
| `editorial/CURRICULUM.md` | 237 | Lesson 7: the raw shape of a tool call, "not run in this course" | The same change |
| `docs/building-ai-features/01-calling-a-model.md` | 230 (and 161) | "This section is not run in this course, because it needs an API key"; "we say nothing more about the API key" | "not run in this module"; a patch version. Line 161 only if open question 2 is approved |
| `docs/building-ai-features/07-facts-up-front-tools-for-the-rest.md` | 147 | "The raw shape, not run in this course." | "not run in this module"; a patch version |
| `editorial/CURRICULUM.md` | 160 | Lesson 3 leaves out "attacks hidden in the data (8)" | By open question 7: "attack messages (8); an instruction inside a document (Module 3, Lesson 3)" |
| `editorial/CURRICULUM.md` | 239 | Lesson 7 leaves out "your own loop on the raw API, memory, several agents (Module 3)" | Add the lesson numbers |
| `editorial/CURRICULUM.md` | 274 | Lesson 9 points to Module 4 for "an API key, a server, real customer data, rollout" | If open question 2 is approved: the key is first used in Module 3, Lesson 5 |
| `editorial/CURRICULUM.md` | 296 to 304 | Shared-topic rows | Add facets: Tests (a search tested apart: M3 L2; sources checked: M3 L3); Prompt injection (an instruction inside a document: M3 L3); Tokens and cost (cached and uncached tokens of a long request: M3 L1, L6); Tools (search as a tool: M3 L4); MCP (a server for other programs: M3 L8); a new row "The loop" (what it is: M1 L1 · what code controls in the SDK's loop: M2 L7 · your own: M3 L5) |
| `editorial/CURRICULUM.md` | 308 | Recurring example: Module 2 | Add Module 3 and its folder |
| `editorial/CURRICULUM.md` | 331 | Open design idea "the model gets two dates" | Done, once the fix in section 7 is made |
| `editorial/CURRICULUM.md` | 340 | "Durable agent state": 2 of 100 postings; home Module 3 or Module 4 | Home: Module 4, Lesson 2. The count disagrees with the findings file (3 of 54); count again in `classification.json` first |
| `editorial/RUNBOOK.md` | 84 | "checkout in Module 1, the shop help desk in Module 2" | Add Modules 3 and 4 |
| `docs/index.md`, `README.md`, `mkdocs.yml` | module lists | Two modules | Only when the first lesson of Module 3 is published |

Lessons 8 and 9 of Module 2 are not published yet; their plans (`m2-lesson-8-plan.md` lines 189 and 208, `m2-lesson-9-plan.md` lines 139, 141, 166, 167, 221) name Modules 3 and 4 without a lesson number and need no change unless open question 1 or 2 changes their sentence.

## 10. Risks

1. **A made-up handbook may be too easy or too odd to search.** It needs near-duplicates (the same lamp in three sizes), pages that share words, and questions in words that the pages do not use. If the first build shows that every search finds everything, the outline changes and the owner sees it.
2. **The model's window is large,** so "send everything" may win on this handbook. Lesson 1 says what follows from each outcome.
3. **A lesson's finding may be "not needed":** the fixed search may equal the search tool (4), and one agent may equal several (7). Both lessons are written to report that, as Module 2, Lesson 7 does. Two such lessons in one module is a question of proportion (open question 6).
4. **The API-key path is untested** in this course so far.
5. **MCP revisions.** Before Lesson 8's help desk is fixed, the build must record which revision the MCP Python SDK, the MCP Inspector, Claude Code and the Agent SDK speak. Claude Code's page says its v2 runtime adds revision 2026-07-28; the READMEs of the Python SDK and the Inspector name none, and the Agent SDK's page names none. A modern and a legacy program fail together, so the stage may have to pin versions or a setting.
6. **Small sets.** With 20 to 40 questions, only large differences show.
7. **Eight lessons is the upper end** of the size asked for (open question 6).

## 11. Open questions for the owner

Each answer names the contracts that change with it.

1. **The bridge from Module 2.** Module 2 ends on "the documents no longer fit into one request". Claude Haiku 5.5 is listed with a 1M-token window, so a handbook that we can write and check may fit. The two wordings ask different questions: "does not fit" asks how to search; "fits, but should not ride along" asks first whether to search. **Recommended:** "When the shop's documents are too many to send with every message, the help desk must search them", and Lesson 1's wider question as drafted. **Changes:** the lines in section 9, rows 2 to 5; Module 3, Lesson 1's problem and question. With the old wording kept, the handbook must be larger than 1M tokens, the "send everything" run goes, and Lesson 1's question is only "how does the help desk find the passages".
2. **An API key from Lesson 5 on.** The Messages API takes an API key, and we found no documented way to call it with the Claude Code login. **Recommended:** Lesson 5 is the first lesson that needs a key and teaches the minimum; Module 4, Lesson 1 owns the key in a product. **Changes:** `CURRICULUM.md` lines 134, 237 and 274, two published sentences (section 9), and Module 4, Lesson 1's "Starts from". If refused: Lesson 5 becomes "read, not run" with stored runs, Lessons 6 and 7 take variant B, and "calling model APIs" stays covered in part.
3. **The runtime after Lesson 5.** **Recommended:** variant A, by the rule in section 4. **Changes:** Lessons 6, 7 and 8 as in the table of section 4, and Module 4, Lesson 1.
4. **Where do embeddings come from?** Anthropic offers no embedding model. **Recommended:** keyword search first, which needs nothing; then an open-weight embedding model on the reader's computer (Anthropic's page names one), so that no new account is needed. To verify in the build that it runs on an ordinary laptop. **Changes:** if it does not run, Lesson 1's embedding search and Lesson 2's hybrid variant use a stored index, and "build an embedding search" leaves Lesson 1's "Reader can".
5. **Who writes the line of context in Lesson 2?** **Recommended:** code, from the title and heading; the article's model-written variant is described. **Changes:** with a model, the index build needs model calls, and Lesson 2's check gets a second variant.
6. **Proportion: eight lessons, four of them on retrieval.** Retrieval is the largest skill of this module in the postings (39%); several agents and MCP are at 19% each and may both end "not needed here". **Recommended:** eight lessons as drafted. **If seven,** fold Lesson 4 into Lesson 5: the search tool is built directly on the own loop. Changes: Lesson 5 gains Lesson 4's "Owns" and its check, the comparison with the SDK uses Module 2's four tools only, and Lesson 3's bridge leads to Lesson 5. The other candidate is Lesson 7 as a section of Lesson 6; then "several agents" is no longer taught with a build, and Lesson 6's bridge leads to Lesson 8.
7. **Who owns an attack hidden in a document?** Module 2, Lesson 3 points to its Lesson 8 for "attacks hidden in the data", and Lesson 8's attacks are customer messages, none inside a record. **Recommended:** Module 3, Lesson 3 owns "an instruction inside a document, as a test", and `CURRICULUM.md` line 160 and the prompt-injection row change (section 9). **Otherwise:** Module 2, Lesson 8 gets one attack inside a parcel record, and Module 3, Lesson 3 only applies it to a page; Lesson 8's plan and check change.
8. **Where do the lesson files live?** **Recommended:** a new folder beside `examples/helpdesk/` that starts from a copy of Module 2's newest help desk (`lesson9.py`), with files named after Module 3's lessons, so that Module 2's files and results stay as published. **Changes:** `CURRICULUM.md` line 308.
9. **Does `propose_refund` belong on the MCP server?** **Recommended:** not in Module 3, with the reason in the lesson: over stdio the caller is whoever started the server, and a tool that proposes money should know the caller's role. It returns in Module 4, Lesson 4 (its open question 4). **Changes:** Lesson 8's "Reader builds".
10. **The order of Lessons 7 and 8, and the title.** The MCP server could also follow Lesson 4, once the search tool exists. **Recommended:** as drafted: the server last, because Lesson 7's search agent is one more tool to think about offering, and the title "Knowledge and larger agents". **Changes with the other order:** the bridges of Lessons 4, 5 and 7, and the help desk as an MCP client moves to after Lesson 5.

## 12. Proposed addition of 2 January 2027: a lesson on many tools

Added at the owner's request on 2 January 2027. Not reviewed. Like the rest of this file, nothing here is decided until the owner approves the outline. Sections 2 to 11 are unchanged and still number the lessons without it; the last part of this section lists what changes if it is accepted.

**Why.** A feature that keeps growing gets more tools, and too many tools, or tools that overlap, can confuse the model: it picks the wrong one, or none. The owner's view is that a reader who keeps extending an AI feature is likely to face this, and that telling when a job needs a tool, and when instructions or code are enough, is an important ability. Module 1, Lesson 3 gives the advice in one table and one paragraph, for a coding agent's MCP server; no lesson measures it for a product. No job-posting figure was counted for this topic.

**Place.** After Lesson 6 (Long conversations and memory) and before Lesson 7 (A second agent), which become Lessons 8 and 9. By then the help desk has six tools: Module 2's four (`get_parcel`, `get_repair`, `propose_refund`, `hand_over`), `search_handbook` (4) and the memory tool (6). So the growth is the module's own, not invented for the lesson. It is kept apart from "A second agent", which starts from a different problem (a broad question fills the request with passages); moving a group of tools to a second agent is one of this lesson's fixes, so the lesson leads into that one.

### Module 3, Lesson 7 (proposed) — When one agent has many tools

- **Question:** when the help desk gets more tools, does the model still pick the right one, and what do you do when it does not?
- **Problem at the start:** the shop adds two jobs, for example changing a delivery address and cancelling an order. Each is one more tool, and one of them overlaps with a tool the help desk already has. Nobody has checked which tool the model picks for each message.
- **Starts from:** a Python function as a tool, facts up front or by tools (Module 2, Lesson 7: apply); limits in code for tools that act (Module 2, Lesson 8: apply); tool names, inputs, results and errors for a model, and "more tools are not always better" (Module 1, Lesson 3: apply); the own loop (5); the memory tool (6).
- **Reader builds:**
    - **A test of tool choice:** made-up messages, each with the tool or tools it should use and the ones it must not use, written before the run. Code scores the tool calls of each run, as Module 2, Lesson 7 scores wrong actions by the final result.
    - **The help desk with more tools:** the six tools, then eight or more, with one overlapping pair on purpose. The same test before and after.
    - **Fixes, each measured on its own:** merge the overlapping tools into one; clearer names and descriptions; offer only the tools that a step needs; and, named for the next lesson, a group of tools in a second agent.
    - **The decision for each new job:** code, a tool or instructions. Code for what code can decide in advance; a tool for a fact that code cannot know to fetch in advance, or for an action; instructions for how to write and choose, with the test "what happens if the model ignores it?".
- **Check:** the tool-choice test with six tools and with more, runs alternating, at least 5 per side; the main test set, so that a fix that helps tool choice does not make replies worse. The rule is written first (section 5 form below). The lesson reports the result as it comes: if the model picks as well with more tools, the finding is that this help desk does not need a fix yet, and the lesson still teaches the test, because another feature, model or set of tools can behave differently.
- **Reader can:** decide whether a new job needs code, a tool or instructions; write a test of tool choice; measure what more tools do to it; and choose a fix by measurement.
- **Owns:** the choice between code, a tool and instructions for a product's agent; a test of tool choice; how many tools an agent gets, and overlapping tools; merging, describing and offering fewer tools as fixes.
- **Leaves out:** the interface of one tool as advice (Module 1, Lesson 3); the size of a tool's result (4); a second agent as a build (the next lesson); choosing between a tool, a skill and an MCP server for a coding agent (Module 1, Lesson 3).
- **Next problem:** the right tools, but a broad question ("which of your lamps can stand outside?") still loads many passages before the first answer, and the searches run one after another. This is Lesson 6's "Next problem" today, and it moves here.

**Form of the rule (section 5):** a test of about 40 messages for tool choice and the main test set (30). "More tools make choice worse" means at least 3 more wrong choices of 40 in every pair of runs; a fix is "better" only if it is better by the same margin on the same messages, runs alternating, and the main test set is not more than D = 2 lower.

**Sources to read before the draft:** Anthropic, [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) (too many or overlapping tools; consolidating tools; namespacing), already in section 8 for Lesson 4; Anthropic, [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) (a human engineer who cannot say which tool fits; Module 1, Lesson 3 gives it in its own words, so check the exact wording); the Claude docs on loading tools on demand, if a documented way exists for the SDK and for the Messages API: to find and read, not yet opened.

**Changes if it is accepted:**

| Where | Change |
|---|---|
| Section 1 | The module goal adds: "decide whether a job needs code, a tool or instructions, and measure whether more tools confuse the model" |
| Section 2, story table | A new row 7 with this lesson's problem, question and "Ends on"; today's rows 7 and 8 become 8 and 9; Lesson 6's "Ends on" leads to this lesson |
| Section 2, "Who decides and who acts" | A new row 7: the model chooses among more tools; code decides which tools each step offers, and scores the choice |
| Section 3 | This contract as Lesson 7; today's Lessons 7 and 8 renumbered, with every "(7)" and "Lesson 8" in their contracts; Lesson 6's "Next problem" replaced by the problem above |
| Section 4 | "Lessons 6 to 8" becomes "Lessons 6 to 9"; the table's Lesson 7 and Lesson 8 rows become 8 and 9 |
| Section 5 | A new row 7 with the rule above; rows 7 and 8 become 8 and 9 |
| Section 8 | The sources above, for Lesson 7 |
| Sections 10 and 11 | Risk 3 and open question 6 count nine lessons; risk 7 says nine is above the size asked for; open question 10 names Lessons 8 and 9 |
| `editorial/CURRICULUM.md` | The row "Tool design for a product's agent" under "Topics no lesson covers yet" names this lesson as its planned home |
