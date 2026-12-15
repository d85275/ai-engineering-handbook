import json, re, html, sys, urllib.request, urllib.parse, concurrent.futures as cf
OUT = sys.argv[1]
UA = {"User-Agent": "Mozilla/5.0 (research script)"}
def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            return json.load(r)
    except Exception as e:
        return None
def clean(t):
    t = html.unescape(t or ""); t = re.sub(r"<[^>]+>", " ", t); t = html.unescape(t)
    return re.sub(r"\s+", " ", t).strip()
TITLE = re.compile(r"\b(AI|A\.I\.|LLMs?|GenAI|Generative AI|Agents?|Agentic|Applied AI)\b", re.I)
BAD = re.compile(r"sales|solutions?|account|recruit|manager|director|head of|vp|intern|research scientist|scientist|designer|marketing|counsel|policy|operations|support|hardware|datacenter|data center|go-to-market|gtm|partner|customer|writer|analyst|product manager|program", re.I)
def ok(title): return bool(TITLE.search(title)) and "engineer" in title.lower() and not BAD.search(title)
GH = "stripe airbnb databricks gitlab datadog cloudflare twilio duolingo instacart robinhood dropbox pinterest reddit lyft coinbase brex figma discord asana airtable gusto affirm anthropic scaleai glean intercom elastic mongodb okta samsara toast chime grammarly vercel webflow mercury hightouch fivetran gitguardian contentful attentive faire checkr carta flexport nuro waymo hubspot squarespace zapier calendly tripadvisor etsy wayfair peloton spotify block sofi plaid benchling verkada abnormalsecurity clickup amplitude mixpanel launchdarkly pagerduty newrelic sumologic postman temporal cockroachlabs grafanalabs dbtlabs".split()
AS = "ramp notion linear openai perplexity elevenlabs harvey decagon sierra retool posthog supabase langchain clay mercor hebbia writer cohere anysphere replit modal deepgram vapi cartesia baseten together-ai pinecone weaviate langfuse braintrust arize hex runway character cognition lovable bolt n8n zip rippling deel vanta drata watershed whatnot quora airwallex".split()
jobs = []
def gh(c):
    d = get(f"https://boards-api.greenhouse.io/v1/boards/{c}/jobs?content=true")
    r = []
    for j in (d or {}).get("jobs", []):
        if ok(j["title"]):
            r.append(dict(src="greenhouse", company=c, title=j["title"], date=j.get("first_published") or j.get("updated_at"), url=j.get("absolute_url"), loc=(j.get("location") or {}).get("name"), text=clean(j.get("content"))))
    return r
def ash(c):
    d = get(f"https://api.ashbyhq.com/posting-api/job-board/{c}")
    r = []
    for j in (d or {}).get("jobs", []):
        if ok(j["title"]):
            r.append(dict(src="ashby", company=c, title=j["title"], date=j.get("publishedAt"), url=j.get("jobUrl"), loc=j.get("location"), text=clean(j.get("descriptionPlain") or j.get("descriptionHtml"))))
    return r
with cf.ThreadPoolExecutor(16) as ex:
    for r in ex.map(gh, GH): jobs += r
    for r in ex.map(ash, AS): jobs += r
for q in ["ai engineer", "llm engineer", "applied ai", "genai engineer"]:
    d = get("https://remotive.com/api/remote-jobs?search=" + urllib.parse.quote(q))
    for j in (d or {}).get("jobs", []):
        if ok(j["title"]):
            jobs.append(dict(src="remotive", company=j["company_name"], title=j["title"], date=j["publication_date"], url=j["url"], loc=j.get("candidate_required_location"), text=clean(j["description"])))
# HN Who is hiring, Dec + Nov 2026
for sid in ["50716606", "50338728"]:
    d = get(f"https://hn.algolia.com/api/v1/items/{sid}")
    for k in (d or {}).get("children", []):
        t = clean(k.get("text"))
        first = t[:200]
        if re.search(r"\b(AI|LLM|GenAI|Applied AI)\s+Engineer", first, re.I) or re.search(r"\bAI Engineer", t[:600]):
            comp = first.split("|")[0].strip()[:60]
            jobs.append(dict(src="hn", company=comp, title=first[:120], date=k.get("created_at"), url=f"https://news.ycombinator.com/item?id={k['id']}", loc="", text=t))
json.dump(jobs, open(OUT, "w"))
from collections import Counter
print(len(jobs), Counter(j["src"] for j in jobs))
