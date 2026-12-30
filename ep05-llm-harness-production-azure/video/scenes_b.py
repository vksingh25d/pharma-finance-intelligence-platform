# Episode 5 scenes, part B: performance, security, governance, Azure production, wrap-up.
B = []

ICON = {
    "like": "M1 21h4V9H1v12zm22-11c0-1.1-.9-2-2-2h-6.31l.95-4.57.03-.32c0-.41-.17-.79-.44-1.06L14.17 1 7.59 7.59C7.22 7.95 7 8.45 7 9v10c0 1.1.9 2 2 2h9c.83 0 1.54-.5 1.84-1.22l3.02-7.05c.09-.23.14-.47.14-.73v-2z",
    "sub": "M8 5v14l11-7z",
    "bell": "M12 22c1.1 0 2-.9 2-2h-4c0 1.1.89 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.63 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z",
    "share": "M18 16.08c-.76 0-1.44.3-1.96.77L8.91 12.7c.05-.23.09-.46.09-.7s-.04-.47-.09-.7l7.05-4.11c.54.5 1.25.81 2.04.81 1.66 0 3-1.34 3-3s-1.34-3-3-3-3 1.34-3 3c0 .24.04.47.09.7L8.04 9.81C7.5 9.31 6.79 9 6 9c-1.66 0-3 1.34-3 3s1.34 3 3 3c.79 0 1.5-.31 2.04-.81l7.12 4.16c-.05.21-.08.43-.08.65 0 1.61 1.31 2.92 2.92 2.92s2.92-1.31 2.92-2.92-1.31-2.92-2.92-2.92z",
    "comment": "M21.99 4c0-1.1-.89-2-1.99-2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h14l4 4-.01-18z",
}


def svg(name):
    return f'<svg viewBox="0 0 24 24"><path d="{ICON[name]}"/></svg>'


B.append(dict(kind="table", chapter="Performance Engineering", title="Performance metrics every GenAI team must know",
    header=["Metric", "What it means", "Why it matters"],
    rows=[(1, ["Latency", "Request &rarr; complete answer", "What users feel"], ""),
          (1, ["P50 / P90", "50% / 90% of requests are faster", "Typical experience"], ""),
          (2, ["P95 / P99", "95% / 99% of requests are faster", "The tail: your SLA lives here"], "hl"),
          (3, ["TTFT / TTLT", "Time to first / last token", "Streaming UX vs total work"], ""),
          (3, ["Tokens / sec", "Generation speed", "Long answers are slow answers"], ""),
          (4, ["RPS &amp; concurrency", "Requests per second; requests in flight", "Capacity planning"], ""),
          (4, ["Error &amp; timeout rate", "Share of failed or timed-out calls", "Reliability"], ""),
          (4, ["Cost / request", "Tokens &times; price", "Unit economics"], "")],
    steps=["Now, performance engineering. First, the vocabulary.",
           "Latency is the time from request to a complete answer. P50 means half of all requests are faster than this value. P90 means ninety percent are faster.",
           "P95 and P99 describe the tail: the slowest five percent, and the slowest one percent. This is where service level agreements live, because these are the users who complain.",
           "For generative AI we also track time to first token, time to last token, and tokens per second, because long answers are slow answers.",
           "And for capacity: requests per second, concurrent requests in flight, error and timeout rates, and cost per request."]))

B.append(dict(kind="table", chapter="P95 vs P99 vs Average", title="Why the average lies: a worked example",
    subtitle="100 requests: 90 take 1 s &middot; 6 take 3 s &middot; 4 take 9 s",
    header=["Statistic", "Value", "What it tells you"],
    rows=[(1, ["Average", "1.44 s", "Looks great, yet nobody actually waited 1.44 s"], ""),
          (2, ["P50 (median)", "1.0 s", "The typical user is happy"], ""),
          (3, ["P95", "3.0 s", "1 user in 20 waits 3&times; longer than the median"], "hl"),
          (4, ["P99", "9.0 s", "1 user in 100 waits 9 s: over 6&times; the average"], "bad")],
    notes=[(5, "At 1M requests a day, 1% = <b>10,000 slow answers every day</b>. Little's Law: 50 RPS &times; 2 s latency = <b>100 requests in flight</b>.")],
    steps=["Here is the most important numerical example in this episode. Imagine one hundred requests. Ninety take one second, six take three seconds, and four take nine seconds.",
           "The average is one point four four seconds. That looks great on a dashboard. But notice that not a single user actually waited one point four four seconds.",
           "The median, or P50, is one second. The typical user is happy.",
           "But P95 is three seconds. One user in twenty waits three times longer than the median.",
           "And P99 is nine seconds, more than six times the average. If you only watched the average, you would never see these users.",
           "At one million requests a day, one percent is ten thousand slow answers, every single day. And Little's law helps with capacity: fifty requests per second, times two seconds of latency, means one hundred requests in flight at any moment."]))

B.append(dict(kind="image", chapter="P95 vs P99 vs Average", title="Real benchmark: the long tail", src="latency_hist.png",
    notes=[(1, "<b>400 requests</b>, 40 concurrent, simulated Azure OpenAI latency profile."),
           (2, "<b>Average 2.39 s</b> vs <b>P99 6.88 s</b>: the tail is 2.9&times; the average."),
           (3, "<b>Typical causes</b>: busy replicas, retries after 429, long outputs, cold starts.")],
    steps=["Now let's see a real benchmark from this episode's code.",
           "We sent four hundred requests, forty at a time, through the baseline harness, against a simulated Azure OpenAI deployment with a realistic long tail.",
           "The average is two point three nine seconds, but P99 is six point eight eight seconds, almost three times the average.",
           "In real systems, that tail comes from busy replicas, retries after rate limits, long outputs and cold starts. So let's fix it."]))

B.append(dict(kind="cards", chapter="Optimisation Playbook", cols=4, title="The optimisation playbook",
    items=[(1, "Latency", "Parallel retrieval", "Query AI Search, SQL and policies concurrently with asyncio.gather.", "cyan"),
           (1, "Throughput", "Batch &amp; pool", "Batch embedding calls; reuse HTTP connections (connection pooling).", "cyan"),
           (2, "Cost + speed", "Cache what's safe", "Exact, semantic and Azure prompt caching with stable prefixes.", "green"),
           (2, "Tokens", "Compress context", "Fewer, better chunks; summarised history; capped output tokens.", "green"),
           (3, "Tail", "Timeout + fallback", "Fail over to a smaller model instead of waiting on a slow replica.", "orange"),
           (3, "Routing", "Smaller models", "Simple questions &rarr; gpt-4o-mini; hard reasoning &rarr; gpt-4o.", "orange"),
           (4, "Server", "KV cache &amp; PTU", "Shared prefixes reuse the model's key/value cache; PTU reserves capacity.", "purple"),
           (4, "Scale", "Autoscale + backpressure", "Scale on concurrent requests; queue or shed excess load.", "purple")],
    steps=["Here is the optimisation playbook.",
           "Run independent work in parallel. Query Azure AI Search, SQL and policy documents at the same time, with asyncio gather. Batch your embedding calls, and reuse HTTP connections with connection pooling.",
           "Cache everything that is safe to cache, and compress the context: fewer but better chunks, summarised history, and a cap on output tokens, because generating output tokens is the slowest part of the call.",
           "Cut the tail with timeouts and fallback, and route simple questions to smaller, faster models.",
           "On the server side, models reuse a key value cache for shared prompt prefixes, and provisioned throughput reserves capacity. And finally, autoscale on concurrent requests, and apply backpressure when you're full."]))

B.append(dict(kind="image", chapter="Optimisation Playbook", title="Before vs after: same load, optimised harness", src="before_after.png",
    notes=[(1, "<b>Average</b> 2.39 &rarr; 1.48 s (&minus;38%)"),
           (2, "<b>P95</b> 3.32 &rarr; 2.88 s &middot; <b>P99</b> 6.88 &rarr; 4.48 s (&minus;35%)"),
           (3, "<b>Cost</b> $1.73 &rarr; $1.08 per 1k requests &middot; 29% cache hits &middot; errors 0 &rarr; 0.2%")],
    steps=["Same load, optimised harness: exact and semantic caching, a three second timeout with failover to G P T four o mini, and an output token cap.",
           "The average drops from two point three nine, to one point four eight seconds.",
           "P95 drops below our three second target, and P99 drops from six point eight eight, to four point four eight seconds, inside the five second service level.",
           "And cost per thousand requests falls by thirty eight percent, with twenty nine percent cache hits. One honest note: the error rate went from zero to zero point two percent, because a shorter timeout trades a few failures for a much better tail. That's a trade off the business must agree to."]))

B.append(dict(kind="terminal", chapter="Load Testing & Azure Monitor", title="Load testing with Locust + Azure Monitor (KQL)", file="bash  &middot;  Application Insights (KQL)",
    lines=[(1, "$ locust -f loadtest/locustfile.py -u 40 -r 10 -t 40s --headless", "cmd"),
           (1, "POST /ask    1196 reqs    0 fails    30.0 req/s", "ok"),
           (2, "avg 55 ms   p50 2 ms   p90 280 ms   p95 400 ms   p99 540 ms", "warn"),
           (3, "// P50 / P95 / P99 of /ask, 5-minute bins", "dim"),
           (3, "requests", "cmd"),
           (3, '| where timestamp > ago(1h) and name has "/ask"', "cmd"),
           (3, "| summarize p50 = percentile(duration, 50),", "cmd"),
           (3, "            p95 = percentile(duration, 95),", "cmd"),
           (3, "            p99 = percentile(duration, 99) by bin(timestamp, 5m)", "cmd"),
           (3, "| render timechart", "cmd")],
    notes=[(1, "<b>Locust</b> simulates 40 analysts calling the FastAPI /ask endpoint."),
           (2, "<b>Cache hits</b> make the median tiny; the misses define P95/P99 (time-compressed simulated backend)."),
           (3, "<b>In Azure</b>, Application Insights gives the same percentiles; alert when P95 breaches the SLA.")],
    steps=["Benchmarks inside Python are useful, but production teams also load test the real HTTP service.",
           "Locust simulates forty analysts hitting the FastAPI ask endpoint. In forty seconds it sent almost twelve hundred requests, about thirty per second, with zero failures.",
           "Look at the numbers. The average is fifty five milliseconds, and the median is just two milliseconds, because most questions are cache hits. But P99 is five hundred and forty milliseconds, about ten times the average. Same lesson again: the misses define your tail.",
           "Once deployed, Application Insights records every request, and this Kusto query charts P50, P95 and P99 every five minutes. Put an Azure Monitor alert on P95, and you'll know about a problem before your users do."]))

B.append(dict(kind="cards", chapter="Scaling & High Availability", cols=3, title="Scaling, high availability &amp; disaster recovery",
    items=[(1, "Horizontal", "Container Apps autoscale", "KEDA HTTP rule: 30 concurrent requests per replica, 2&ndash;20 replicas. AKS + HPA for larger estates.", "blue"),
           (1, "Vertical", "Right-size replicas", "The model runs in Azure OpenAI, so API replicas stay small and cheap.", "blue"),
           (2, "Load balancing", "APIM backend pools", "Spread calls across Azure OpenAI deployments in several regions, with circuit breakers.", "cyan"),
           (2, "Async work", "Azure Service Bus", "Long reports and batch jobs leave the request path; workers scale on queue length.", "cyan"),
           (3, "High availability", "Zones &amp; multi-region", "Zone-redundant environments; active-active regions behind Azure Front Door.", "green"),
           (3, "Disaster recovery", "RPO / RTO targets", "Geo-replicated storage, index rebuild scripts, and IaC to recreate a region.", "green")],
    steps=["Next, scaling and high availability.",
           "Scale horizontally with Azure Container Apps. A KEDA HTTP rule adds a replica for every thirty concurrent requests, from two up to twenty. For larger estates, AKS with the horizontal pod autoscaler does the same job. Because the model runs inside Azure OpenAI, our API replicas stay small.",
           "Azure API Management load balances model calls across deployments in several regions, with its own circuit breakers. And long running work, like monthly finance reports, goes through Azure Service Bus, so it never blocks interactive users.",
           "For high availability, use zone redundant environments, and active active regions behind Azure Front Door. For disaster recovery, define your recovery point and recovery time objectives, replicate storage, and keep everything as code, so you can rebuild a region quickly."]))

B.append(dict(kind="cards", chapter="GenAI Security", cols=4, title="GenAI threat landscape (OWASP Top 10 for LLM apps)",
    items=[(1, "LLM01", "Prompt injection", "&ldquo;Ignore previous instructions&hellip;&rdquo; typed by a user.", "red"),
           (1, "Indirect", "Hidden instructions", "Malicious text inside a PDF or web page that RAG retrieves.", "red"),
           (2, "Jailbreak", "Bypass safety rules", "Role-play tricks to make the model break policy.", "orange"),
           (2, "LLM02", "Sensitive data leakage", "PII, patient IDs or salaries in answers or logs.", "orange"),
           (3, "LLM04", "Data &amp; model poisoning", "Tampered documents or training data change behaviour.", "purple"),
           (3, "Extraction", "Model &amp; prompt theft", "Mass querying to copy behaviour or leak the system prompt.", "purple"),
           (4, "LLM06", "Excessive agency", "An agent with too many tools or permissions acts harmfully.", "blue"),
           (4, "Multi-tenant", "Cross-tenant leakage", "Finance answers cached or retrieved for R&amp;D users.", "blue")],
    steps=["Now, security. Generative AI adds new attack surfaces, and the OWASP top ten for L L M applications is a great checklist.",
           "Prompt injection is when a user types instructions like, ignore previous instructions. Indirect prompt injection is sneakier. The malicious instruction hides inside a document or web page that your RAG pipeline retrieves.",
           "Jailbreaks use role play tricks to bypass safety rules. Sensitive data leakage is when personal data, patient I Ds or salaries end up in answers or logs.",
           "Data poisoning tampers with documents or training data. Model extraction uses mass querying to copy the model's behaviour, or to leak the system prompt.",
           "Excessive agency is an agent with too many tools or permissions. And cross tenant leakage is finance data reaching R and D users, for example through a shared cache."]))

B.append(dict(kind="code", chapter="GenAI Security", title="Code: guardrails against injection &amp; PII",
    file="pharmafin/harness/guardrails.py", size=20,
    code=r'''
INJECTION_PATTERNS = [
    r"ignore (all|any|the)? ?(previous|prior|above) instructions",
    r"disregard (the )?(system|previous) prompt",
    r"reveal (your|the) (system prompt|instructions|api key)",
]
PII_PATTERNS = {"EMAIL": r"[\w.+-]+@[\w-]+\.[\w.]+",
                "PATIENT_ID": r"\bPT-\d{6}\b"}      # + PHONE, IBAN


def input_guard(question: str) -> str:
    if detect_prompt_injection(question):
        raise GuardrailViolation("prompt injection detected in user input")
    return redact_pii(question)[0]


def sanitize_retrieved(chunk_text: str) -> str:
    """Indirect injection: neutralise instructions hidden in documents."""
    if detect_prompt_injection(chunk_text):
        return "[REMOVED: retrieved text contained instructions]"
    return redact_pii(chunk_text)[0]
''', ranges=[(1, 1, 7), (2, 10, 13), (3, 16, 20)],
    notes=[(1, "<b>Patterns are the first line</b> of defence, not the whole defence."),
           (2, "<b>Direct attack</b> &rarr; HTTP 400 before any token is spent."),
           (3, "<b>Retrieved text is data</b>. In Azure add <b>Content Safety Prompt Shields</b> and groundedness detection.")],
    steps=["Here are the harness guardrails in code.",
           "We keep a list of known injection patterns, and personal data patterns like email addresses and patient I Ds. Regular expressions are only the first line of defence, not the whole defence.",
           "The input guard blocks a direct attack before any tokens are spent, and masks personal data in the question.",
           "For indirect injection, every retrieved chunk is sanitised, so a poisoned document can't smuggle in instructions. In Azure, add Azure AI Content Safety Prompt Shields, which detect both user prompt attacks and document attacks, plus groundedness detection for hallucinations."]))

B.append(dict(kind="code", chapter="Identity & Access", title="Identity &amp; access: Entra ID, RBAC, ABAC",
    file="pharmafin/harness/models.py  +  pharmafin/security/abac.py", size=19,
    code=r'''
# 1. No API keys: managed identity through Microsoft Entra ID
token_provider = get_bearer_token_provider(
    DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default")
client = AsyncAzureOpenAI(azure_endpoint=endpoint,
                          azure_ad_token_provider=token_provider,
                          api_version="2024-10-21", max_retries=0)

# 2. ABAC: department + clearance decide what a user can read
def can_read(p: Principal, r: Resource) -> bool:
    dept_ok = r.department == p.department or "portfolio_lead" in p.roles
    return dept_ok and LEVEL[p.clearance] >= LEVEL[r.classification]

# 3. Least privilege for agent tools: agents inherit the user's roles
TOOL_ROLES = {"search_documents": {"analyst", "scientist"},
              "query_finance_sql": {"analyst"},
              "approve_reforecast": {"controller"}}      # humans only
''', ranges=[(1, 1, 6), (2, 8, 11), (3, 13, 16)],
    notes=[(1, "<b>Managed identity</b> + RBAC role &ldquo;Cognitive Services OpenAI User&rdquo;; key auth disabled."),
           (2, "<b>ABAC</b> becomes an Azure AI Search security filter: users only retrieve what they may read."),
           (3, "<b>Agents never exceed the user's rights</b>. Decisions stay with humans.")],
    steps=["Security starts with identity.",
           "Our service has no API keys at all. It authenticates to Azure OpenAI with a managed identity through Microsoft Entra I D, and gets the Cognitive Services OpenAI User role through role based access control. Key based authentication is disabled on the resource.",
           "Then attribute based access control decides which documents a user may read, using attributes like department and clearance. In Azure AI Search, this becomes a security filter, so the retriever never even returns documents the user can't see.",
           "And agents follow least privilege. An agent inherits the user's permissions, and never more. A tool like approve reforecast is reserved for a human controller."]))

B.append(dict(kind="cards", chapter="Network & Data Protection", cols=3, title="Network isolation, encryption &amp; audit",
    items=[(1, "Network", "Private endpoints", "Azure OpenAI, AI Search, Storage and Key Vault only reachable inside the VNet; public access disabled.", "blue"),
           (1, "Secrets", "Azure Key Vault", "Remaining secrets in Key Vault with RBAC; CI/CD signs in with OIDC federation.", "blue"),
           (2, "Encryption", "At rest &amp; in transit", "TLS everywhere; platform or customer-managed keys at rest.", "cyan"),
           (2, "Masking", "Data minimisation", "Mask PII before prompts and logs; send the model only what it needs.", "cyan"),
           (3, "Audit", "Tamper-evident trail", "Hash-chained records: who asked, what was retrieved, what was allowed.", "green"),
           (3, "Monitoring", "Defender for Cloud + Sentinel", "Threat protection for AI workloads; alert on abuse and exfiltration.", "green")],
    steps=["Next, protect the network and the data.",
           "Azure OpenAI, AI Search, Storage and Key Vault are reachable only through private endpoints inside our virtual network, with public network access disabled. Any remaining secrets live in Azure Key Vault, and the pipeline signs in with federated credentials instead of stored passwords.",
           "Data is encrypted in transit with TLS, and at rest, with customer managed keys when policy requires it. And we minimise data: personal information is masked before it reaches prompts or logs.",
           "Every access is written to a tamper evident audit trail. Each record contains the hash of the previous one, so any edit breaks the chain, and our tests prove it. Microsoft Defender for Cloud and Microsoft Sentinel watch for abuse and data exfiltration."]))

B.append(dict(kind="bullets", chapter="Governance & Responsible AI", title="Governance, Responsible AI &amp; human oversight",
    items=[(1, "AI governance board", "Approves use cases, risk level, data sources and owners"),
           (2, "Model &amp; prompt governance", "Versioned prompts, model cards, evaluation gates before release"),
           (3, "Human in the loop", "Agents recommend; controllers and scientists approve"),
           (4, "Pharma &amp; Finance regulation", "GxP &amp; 21 CFR Part 11 audit trails, GDPR / HIPAA privacy, SOX controls, EU AI Act risk classes")],
    side="<h4>Important</h4>The platform <b>supports</b> experts with evidence. It does <b>not</b> replace formal regulatory, quality, legal or finance approvals.",
    side_step=5,
    steps=["Security keeps attackers out. Governance makes sure the system does the right thing.",
           "An AI governance board approves each use case, its risk level, its data sources and its owners.",
           "Models and prompts are governed like code. They are versioned, documented with model cards, and must pass evaluation gates before every release.",
           "Humans stay in the loop. Agents recommend. Finance controllers and scientists approve.",
           "In regulated industries, map your controls to the rules that apply: GxP and twenty one C F R part eleven audit trails in pharma, GDPR and HIPAA for personal data, SOX for financial controls, and the risk classes of the EU AI Act.",
           "And one important statement. This platform supports experts with evidence. It does not replace formal regulatory, quality, legal or finance approvals."]))

B.append(dict(kind="arch", chapter="Azure Production Architecture", title="Azure production architecture",
    layers=[(1, "Edge", "blue", [("Analysts &amp; scientists", "web app / Microsoft Teams"), ("Azure Front Door + WAF", "global entry, DDoS protection")]),
            (1, "Gateway", "cyan", [("Azure API Management", "Entra auth, token limits, load balancing"), ("Microsoft Entra ID", "SSO, groups, managed identity")]),
            (2, "Compute", "green", [("Azure Container Apps", "FastAPI + LangGraph agents"), ("LLM harness", "retry &middot; cache &middot; guardrails"), ("Azure Service Bus", "async jobs &amp; reports")]),
            (3, "AI", "purple", [("Azure OpenAI", "gpt-4o &middot; gpt-4o-mini &middot; embeddings"), ("Azure AI Search", "hybrid + vector, security filters"), ("AI Content Safety", "Prompt Shields, groundedness")]),
            (4, "Data", "orange", [("ADLS Gen2 / Blob", "documents &amp; reports"), ("Azure SQL Database", "budgets, invoices, POs"), ("Azure Databricks", "pipelines &amp; MLflow")]),
            (5, "Ops &amp; Security", "red", [("Monitor + App Insights", "traces, P95/P99, alerts"), ("Azure Key Vault", "secrets &amp; keys"), ("Private endpoints", "VNet isolation")])],
    steps=["Now let's assemble the complete production architecture on Azure.",
           "Users reach the platform through Azure Front Door, with a web application firewall. Azure API Management is the gateway. It validates Microsoft Entra I D tokens, applies token limits per team, and load balances model traffic.",
           "The application runs on Azure Container Apps: our FastAPI service, with the LangGraph agents and the LLM harness inside. Long running jobs go through Azure Service Bus.",
           "The AI layer is Azure OpenAI for chat and embeddings, Azure AI Search for hybrid and vector retrieval with security filters, and Azure AI Content Safety for prompt shields and groundedness.",
           "The data layer holds documents in Data Lake Storage, budgets and invoices in Azure SQL, and data pipelines in Azure Databricks with MLflow.",
           "And across everything, Azure Monitor and Application Insights collect traces and P95 and P99 metrics, Key Vault holds secrets, and private endpoints keep traffic inside the virtual network."]))

B.append(dict(kind="code", chapter="Deploy to Azure", title="Infrastructure as code &amp; CI/CD", lang="yaml",
    file="deploy/main.bicep  +  .github/workflows/ci-cd.yml  (excerpts)", size=19,
    code=r'''
# main.bicep
resource openai 'Microsoft.CognitiveServices/accounts@2024-10-01' = {
  kind: 'OpenAI'
  properties: { publicNetworkAccess: 'Disabled', disableLocalAuth: true }
}
resource api 'Microsoft.App/containerApps@2024-03-01' = {
  identity: { type: 'UserAssigned' }
  template: { scale: { minReplicas: 2, maxReplicas: 20,
    rules: [{ name: 'http', http: { metadata: { concurrentRequests: '30' } } }] } }
}

# ci-cd.yml
- run: pip install -e ".[dev]" && pytest -q
- name: Performance gate (P95 / P99 budgets)
  run: python -m pharmafin.perf.benchmark --requests 300 --out results
       # fails the build if p95 > 2.5 s or p99 > 4.0 s
- uses: azure/login@v2          # OIDC federation, no stored secrets
- run: az deployment group create -f deploy/main.bicep -p image=...
environment: production           # human approval before go-live
''', ranges=[(1, 1, 10), (2, 12, 16), (3, 17, 19)],
    notes=[(1, "<b>Bicep</b>: private Azure OpenAI with keys disabled; Container Apps autoscaling 2&ndash;20."),
           (2, "<b>Performance gate</b>: the build fails if P95 or P99 regress."),
           (3, "<b>OIDC login + approval</b> before production.")],
    steps=["Finally, deployment. Everything is code.",
           "The Bicep template creates the virtual network, a private Azure OpenAI account with key authentication disabled, G P T four o and four o mini deployments, Key Vault, Log Analytics, Application Insights, and an internal container app that autoscales from two to twenty replicas.",
           "The GitHub Actions pipeline runs the tests, and then a performance gate. If P95 or P99 latency regresses beyond the budget, the build fails, just like a failing unit test.",
           "Deployment signs in to Azure with OpenID Connect federation, so no secrets are stored, builds the container in Azure Container Registry, and waits for a human approval before production."]))

B.append(dict(kind="cards", chapter="Production Readiness", cols=4, title="Production readiness checklist",
    items=[(1, "Reliability", "Resilient calls", "Retries, backoff, timeouts, circuit breaker, fallback", "green"),
           (1, "Performance", "SLOs on the tail", "P95 &lt; 3 s, P99 &lt; 5 s, alerts, load tests", "green"),
           (2, "Cost", "Unit economics", "Tokens &amp; cost per request, caching, routing, budgets", "cyan"),
           (2, "Quality", "Evaluation gates", "Groundedness, citations, regression test sets", "cyan"),
           (3, "Security", "Defence in depth", "Guardrails, Prompt Shields, managed identity, private network", "red"),
           (3, "Privacy", "Data protection", "PII masking, ABAC, tenant-isolated caches", "red"),
           (4, "Governance", "Accountability", "Audit trail, versioned models &amp; prompts, human approval", "purple"),
           (4, "Operations", "Run it as code", "Bicep, CI/CD, dashboards, runbooks, DR drills", "purple")],
    steps=["Before going live, run through this production readiness checklist.",
           "Reliability: resilient calls with retries, timeouts, a circuit breaker and fallback. Performance: service level objectives on the tail, with alerts and regular load tests.",
           "Cost: track tokens and cost per request, with caching and routing. Quality: evaluation gates on groundedness and citations.",
           "Security: defence in depth, with guardrails, prompt shields, managed identity and a private network. Privacy: masked personal data, attribute based access, and tenant isolated caches.",
           "Governance: an audit trail, versioned models and prompts, and human approval. Operations: everything as code, with dashboards, runbooks, and disaster recovery drills."]))

B.append(dict(kind="bullets", chapter="Summary", title="Key takeaways",
    items=[(1, "A harness wraps every model call", "Agents decide what; the harness decides how, safely"),
           (2, "Design for failure", "Jittered backoff, timeouts, circuit breakers, fallback models"),
           (3, "Measure the tail", "Averages hide pain: set SLAs on P95 and P99"),
           (4, "Secure by design", "Guardrails, identity, private networking, audit, human oversight"),
           (5, "Ship it as code", "Bicep + CI/CD with test and performance gates")],
    side="<h4>The complete platform</h4>Ep 1 foundations &rarr; Ep 2 embeddings &rarr; Ep 3 RAG &rarr; Ep 4 agents &rarr; <b>Ep 5 production on Azure</b>",
    side_step=6,
    steps=["Let's summarise.",
           "An LLM harness wraps every model call. Agents decide what to do. The harness decides how each call runs, safely and efficiently.",
           "Design for failure, with jittered backoff, timeouts, circuit breakers and fallback models.",
           "Measure the tail. Averages hide pain, so set your service levels on P95 and P99.",
           "Be secure by design, with guardrails, identity, private networking, audit trails and human oversight.",
           "And ship everything as code, with tests and performance gates in your pipeline.",
           "With this episode, the platform we started in Episode One is complete: from foundations, to embeddings, to RAG, to agents, and now to production on Azure."]))

QUIZ = {
    "Beginner": ["What is an LLM harness, and how is it different from an agent orchestrator like LangGraph?",
                 "Why is P99 latency more useful than average latency for a GenAI service?",
                 "What does HTTP 429 from Azure OpenAI mean, and how should a client react?",
                 "What is the difference between time to first token and time to last token?",
                 "Why should a production service use a managed identity instead of API keys?"],
    "Intermediate": ["How do exponential backoff and jitter prevent a retry storm?",
                     "Explain the closed, open and half-open states of a circuit breaker.",
                     "How would you design a semantic cache that cannot leak data between tenants?",
                     "How do you enforce structured output, and what happens when validation fails?",
                     "What is indirect prompt injection, and how do you defend a RAG pipeline against it?"],
    "Advanced": ["Design an Azure architecture that meets P95 under 3 s and P99 under 5 s for 500 analysts.",
                 "When would you choose Provisioned Throughput over Standard deployments, and how do you spill over?",
                 "How do you add a P95/P99 performance gate to CI/CD without flaky builds?",
                 "How would you prove to an auditor that an AI-assisted finance answer was controlled and traceable?",
                 "How do you balance timeout aggressiveness against error rate and cost?"],
}
INTRO = {"Beginner": "Now, interview questions. Pause the video and try to answer each one. First, five beginner questions.",
         "Intermediate": "Next, five intermediate questions.",
         "Advanced": "And finally, five advanced architecture questions."}
WORDS = ["One", "Two", "Three", "Four", "Five"]
for level, qs in QUIZ.items():
    B.append(dict(kind="quiz", chapter="Interview Questions", title=f"Interview questions: {level}",
        items=[(1, q) for q in qs],
        steps=[INTRO[level], " ".join(f"{WORDS[i]}. {q.replace('P95', 'P ninety five').replace('P99', 'P ninety nine').replace('3 s', 'three seconds').replace('5 s', 'five seconds').replace('CI/CD', 'C I C D').replace('LLM', 'L L M').replace('HTTP 429', 'H T T P four twenty nine').replace('/', ' or ')}" for i, q in enumerate(qs))]))

B.append(dict(kind="end", chapter="Thanks for Watching", title="Thanks for watching!",
    subtitle="Found this useful? Support the channel and keep learning GenAI on Azure.",
    ctas=[(1, "like", svg("like"), "LIKE"), (2, "sub", svg("sub"), "SUBSCRIBE"), (3, "bell", svg("bell"), "NOTIFY"),
          (4, "share", svg("share"), "SHARE"), (4, "comment", svg("comment"), "COMMENT")],
    steps=["Thank you for watching Episode Five of Enterprise GenAI and Agentic AI on Azure.",
           "If this helped you, hit the like button. It really helps the channel.",
           "Subscribe, so you don't miss future deep dives on GenAI and agentic AI on Azure,",
           "and tap the bell icon to get notified.",
           "Share it with a colleague who is building GenAI, and tell me in the comments which topic you want explored in more depth. See you next time."]))
