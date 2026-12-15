import json, sys, re
from collections import Counter, defaultdict
jobs = json.load(open(sys.argv[1]))
seen=set(); uniq=[]
for j in jobs:
    base=re.split(r"\s[|(\-–]\s?", j["title"])[0] if j["src"]!="hn" else j["title"]
    k=(j["company"].lower(), re.sub(r"\W+"," ",base.lower()).strip())
    if k in seen or len(j["text"])<500: continue
    if re.search(r"research engineer|data engineer|design engineer|community engineer|security|site reliability|gpu|kernel|machine learning engineer|infrastructure|vision ai|speech|quality software", j["title"], re.I): continue
    if j["src"]=="hn" and re.search(r"^(I'm|I am)|no longer accepting", j["title"], re.I): continue
    seen.add(k); uniq.append(j)
uniq.sort(key=lambda j: j["date"] or "", reverse=True)
per=defaultdict(int); pick=[]
for j in uniq:
    if per[j["company"].lower()]>=3: continue
    per[j["company"].lower()]+=1; pick.append(j)
    if len(pick)==100: break
json.dump(pick, open(sys.argv[2],"w"))
print("unique",len(uniq),"picked",len(pick),"companies",len(per))
print("dates", pick[-1]["date"], "to", pick[0]["date"])
print(Counter(j["src"] for j in pick))
for j in pick: print(j["date"][:10], j["company"][:20], "|", j["title"][:70])
