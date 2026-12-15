import json, glob, sys
from collections import Counter
N = {"S1":"Call model APIs from code","S2":"Prompts","S3":"Structured output / tool calling","S4":"Evals","S5":"Observability / tracing","S6":"Agents (loop + tools)","S7":"Multi-agent / orchestration","S8":"MCP","S9":"Retrieval / RAG / search","S10":"Context / memory / long-running","S11":"AI safety: guardrails, injection, data, permissions","S12":"Latency / cost / tokens / model choice","S13":"Agent frameworks / SDKs","S14":"Fine-tuning / training / RL","S15":"Classic ML","S16":"Voice / multimodal","S17":"Production backend","S18":"Frontend / full-stack","S19":"Work with customers","S20":"Uses AI coding tools","S21":"Builds coding agents / dev tools","S22":"Product sense / prototype to production","S23":"Human-in-the-loop / approval","S24":"Sandboxing / code execution"}
r=[]
for f in sorted(glob.glob(sys.argv[1]+"/result*.json")): r+=json.load(open(f))
print("classified", len(r)); rt=Counter(x["role_type"] for x in r); print(dict(rt))
ai=[x for x in r if x["role_type"]!="not_ai"]; n=len(ai)
def table(rows, label):
    print(f"\n{label} (n={len(rows)})  core% | any%")
    c2=Counter(); c1=Counter()
    for x in rows:
        for k,v in x["skills"].items():
            if v>=1: c1[k]+=1
            if v>=2: c2[k]+=1
    for k in sorted(N, key=lambda k:-c1[k]):
        print(f"  {100*c2[k]/len(rows):4.0f} | {100*c1[k]/len(rows):4.0f}  {k} {N[k]}")
table(ai, "All AI roles")
table([x for x in ai if x["role_type"] in ("product","fde")], "Product + FDE roles")
