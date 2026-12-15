# What AI engineer jobs ask for: 100 postings, December 2026

Collected on 15 December 2026, to decide what the handbook's modules should cover. This is editorial research. It is not a lesson.

## Files

- `postings.md` and `postings.json`: the 100 postings, copied as published (HTML removed), with links.
- `classification.json`: each posting's role type and skills, marked by reading.
- `tables.txt`: the counts below.
- `method/`: the scripts that collected, selected and counted the postings.

**Do not publish `postings.md` or `postings.json`.** They contain other companies' full texts, and some Hacker News posts contain personal names and contact details. A public page should only give counts and links.

## Method

1. **Collection.** Public job APIs: Greenhouse (about 80 companies) and Ashby (about 60 companies), plus Hacker News "Who is hiring" for November and December 2026. LinkedIn was not used: it needs a login and does not allow automated collection. Remotive was queried but returned no matching titles.
2. **Filter.** The title contains AI, LLM, GenAI, agent or agentic, and "engineer". Titles for sales, management, research, data, security, infrastructure, GPU, machine learning and similar roles were removed. Near-duplicates (the same job in several countries) were removed.
3. **Selection.** The 100 most recent postings, at most three per company: 64 companies, published from 6 October to 14 December 2026.
4. **Reading.** Four agents (Sonnet) each read 25 postings in full. For every posting they marked a role type and 24 skills: 2 = main task or requirement, 1 = mentioned. I checked three of their notes against the original texts (Instacart, Okta, Cohere), and all three matched. No other checks of their marks were done.
5. A keyword count was done first. It gave similar results but had clear false matches ("we judge AI by…" counted as evals, "go" counted as the Go language), so the reading results are used.

## Role types

| Role type | Postings |
|---|---|
| Builds AI features into a product | 32 |
| Builds a platform for agents or AI (runtimes, gateways, eval platforms) | 24 |
| Deploys AI with customers (forward deployed, applied AI) | 22 |
| Builds AI tools for the company's own engineers | 14 |
| Not really an AI role | 8 |

## Skills

Percent of postings. "Main" = a main task or requirement; "Any" = main or mentioned. The first columns use the 92 AI roles. The last two use the 54 roles that build products or work with customers, which match the handbook's reader best.

| Skill | Main (92) | Any (92) | Main (54) | Any (54) |
|---|---|---|---|---|
| Production backend engineering | 55 | 88 | 39 | 83 |
| Agents (a loop that uses tools) | 52 | 75 | 56 | 72 |
| Evals | 50 | 61 | 52 | 59 |
| Product sense, prototype to production | 33 | 60 | 46 | 69 |
| Calling model APIs from code | 21 | 51 | 28 | 59 |
| Uses AI coding tools | 27 | 45 | 19 | 37 |
| AI safety (guardrails, injection, data, permissions) | 25 | 43 | 15 | 33 |
| Works with customers | 25 | 42 | 41 | 59 |
| Observability and traces | 16 | 40 | 13 | 41 |
| Latency, cost, tokens, model choice | 16 | 40 | 15 | 41 |
| Retrieval, RAG, search | 20 | 36 | 24 | 39 |
| Context, memory, long tasks | 18 | 29 | 17 | 30 |
| Agent frameworks and SDKs | 12 | 29 | 13 | 26 |
| Structured output, tool calling | 14 | 28 | 17 | 30 |
| MCP | 12 | 28 | 9 | 19 |
| Frontend, full-stack | 11 | 25 | 15 | 26 |
| Builds coding agents or developer tools | 11 | 20 | 2 | 6 |
| Prompts | 8 | 18 | 13 | 22 |
| Human approval of AI actions | 9 | 17 | 9 | 11 |
| Several agents (multi-agent) | 7 | 16 | 9 | 19 |
| Fine-tuning, training, RL | 4 | 14 | 7 | 19 |
| Classic machine learning | 5 | 11 | 9 | 17 |
| Sandboxes for code execution | 2 | 9 | 2 | 4 |
| Voice, multimodal | 4 | 5 | 7 | 9 |

Prompts and structured output are probably undercounted: postings take them for granted when they ask for agents and evals.

## Examples from the postings

- Instacart: golden test sets, evals rerun on every model or prompt change, human approval of material work, scoped identity, audit trail, kill switch.
- Okta: evaluation datasets and replay tests, production failures become regression tests, tests for prompt injection, agents wait for approval.
- Cohere: question sets with held-out cases, "correct-or-decline" rates, regression tests in CI.
- Decagon, Lovable: failures from real use and traces feed new evals.
- Zip: write requirements, test cases and evals before an agent goes live.
- Mercury: define with the compliance team what "working correctly" means, then build tests that prove it.
- Coinbase: tool calling with recovery from partial failures; one-tap approval of trades.
- Vercel: agents whose state survives crashes; sandboxed code execution.

## Limits

Added after Fable's review on 15 December 2026, which recomputed every figure from `classification.json` and found them correct:

- **Small sample.** With 54 roles, a figure of 39% is uncertain by about 13 points either way. "Retrieval is named less often than evals and agents" holds; the size of the gap does not.
- **Repeated companies.** 7 of the 13 roles with retrieval as a main task come from three companies (Databricks 3, Reddit 2, Writer 2). Counted once per company (42 companies), the "any" figures are retrieval 36%, evals 60%, agents 79%. The order is the same.
- **The title filter leans against some skills.** It removed titles with "machine learning engineer", "speech", "vision", "solutions" and "customer". So the low figures for retrieval, fine-tuning and voice are partly caused by the filter.
- **Platform roles.** Leaving them out does not change retrieval (42% in platform roles), but it lowers AI safety (58% there) and MCP (50% there).
- **Prompts and structured output** are low because the postings rarely name them (a keyword count gives 30% and 22%), not because the agents missed them.
- **Tools.** No posting of the 92 names Langfuse, and at most 5 name any eval or tracing tool.
- **Not in the data:** tool design and where state is kept. Only 3 of 54 postings mention durable state. Teaching these rests on our trials and on design reasoning.

- I chose the companies, from US-centred tech and AI companies that use Greenhouse or Ashby. Large non-tech employers, consultancies and LinkedIn-only postings are missing.
- One period (October to December 2026). Titles were filtered by my rules.
- Hacker News posts are often short, so their marks rest on little text.
- Agents marked the skills. Only three notes were checked by hand.
