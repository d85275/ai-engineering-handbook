import json, re, sys
p = json.load(open(sys.argv[1]))
S = {
 "LLM/model APIs (OpenAI, Anthropic, Claude, GPT, Gemini, LLM)": r"\bLLMs?\b|OpenAI|Anthropic|Claude|\bGPT|Gemini|foundation model|large language model",
 "Prompts / prompt engineering": r"\bprompt",
 "Tool calling / structured output / function calling": r"function.calling|tool.use|tool.calling|structured output|JSON schema|tool use",
 "Agents / agentic": r"\bagents?\b|agentic",
 "Multi-agent / orchestration": r"multi.?agent|orchestrat",
 "MCP": r"\bMCP\b|Model Context Protocol",
 "Retrieval / RAG / embeddings / vector / search": r"\bRAG\b|retrieval|vector|embedding|semantic search|pgvector|pinecone|weaviate",
 "Evals / evaluation": r"\bevals?\b|evaluation|LLM.as.a.judge|\bjudges?\b|benchmark",
 "Observability / tracing / monitoring": r"observability|tracing|\btraces?\b|monitoring|langfuse|langsmith|braintrust|arize",
 "Guardrails / safety / hallucination / prompt injection / PII": r"guardrail|prompt injection|hallucinat|red.team|\bPII\b|jailbreak|responsible AI|AI safety",
 "Latency / cost / tokens / caching": r"latency|\bcosts?\b|cost.efficien|\btokens?\b|caching|throughput",
 "Context / memory": r"context engineering|context window|\bmemory\b|long.running",
 "Agent frameworks (LangChain, LangGraph, LlamaIndex, CrewAI, SDKs, DSPy)": r"LangChain|LangGraph|LlamaIndex|CrewAI|AutoGen|Agent SDK|DSPy|AI SDK|Pydantic AI|Mastra|Semantic Kernel",
 "Fine-tuning / training / RL": r"fine.?tun|RLHF|\bLoRA\b|post.?train|reinforcement learning|train(ing)? models",
 "ML fundamentals (PyTorch, TensorFlow, ML)": r"PyTorch|TensorFlow|\bML\b|machine learning",
 "Production / deploy / scale": r"\bproduction\b|deploy|scalab|reliab",
 "Python": r"\bPython\b",
 "TypeScript / JavaScript / React": r"TypeScript|JavaScript|\bReact\b|Node",
 "Go / Java / Rust": r"(?-i:\bGo\b)|Golang|\bJava\b|\bRust\b",
 "Cloud / Kubernetes": r"\bAWS\b|\bGCP\b|Azure|Kubernetes|\bk8s\b|Docker",
 "Customers / forward deployed": r"forward.deployed|customer-facing|with customers|customers'",
 "Uses AI coding tools (Cursor, Claude Code, Copilot)": r"Cursor|Claude Code|Copilot|Codex|AI coding|AI-assisted|coding agents?",
 "Voice / multimodal": r"\bvoice\b|speech|multimodal|multi-modal|audio",
 "Data / SQL / pipelines": r"\bSQL\b|data pipeline|\bETL\b|Spark|Snowflake",
 "Security / permissions / identity": r"permission|authori[sz]ation|(?<!gender )identity(?! or expression)|access control|sandbox",
 "Product sense / ambiguity / end to end": r"product sense|product.minded|end.to.end|ambigu|0.to.1|zero.to.one",
}
n=len(p); rows=[]
CHECK=set(sys.argv[2:])
for k,rx in S.items():
    hits=[j for j in p if re.search(rx, j["text"]+" "+j["title"], re.I if k not in ("Python",) else re.I)]
    rows.append((len(hits),k))
    if k in CHECK:
        import random; random.seed(1)
        for j in random.sample(hits,min(4,len(hits))):
            m=re.search(rx,j["text"],re.I); print("   ["+k[:12]+"]",j["text"][max(0,m.start()-70):m.end()+70] if m else j["title"])
for c,k in sorted(rows, reverse=True): print(f"{c:3d}%  {k}")
