"""Episode 1 - From Business Problem to AI Architecture: scenes, narration, diagrams, thumbnail."""

from __future__ import annotations

from pathlib import Path

from video.engine.build import Scene
from video.engine.components import bullets, card, code, heading, image, rv, snippet, table, terminal
from video.engine.diagram import COLORS, Diagram, Edge, Group, Node, Sequence, seq_html, to_html

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ICONS = REPO / "video" / "assets" / "icons"
OUT = {p.stem: p.read_text().rstrip() for p in (HERE / "outputs").glob("*.txt")}

META = {"series": "Enterprise GenAI &amp; Agentic AI on Azure", "episode": "SERIES 1 &middot; EPISODE 1",
        "footer": "EP 01 &middot; <b>AI Fundamentals &middot; Classification &middot; Inference &middot; Azure AI Architecture</b>"}


def ic(name: str, size: int = 60) -> str:
    return f'<img src="{(ICONS / f"{name}.svg").as_uri()}" style="width:{size}px;height:{size}px">'


def badge(text: str, color: str = "#0078d4") -> str:
    return f'<span class="num" style="background:{color}">{text}</span>'


def line(src: str, text: str) -> int:
    return next(i + 1 for i, row in enumerate(src.splitlines()) if text in row)


# ---------------------------------------------------------------- diagrams
AGENT_Y = {"research": 20, "clinical": 178, "finance": 336, "compliance": 494, "reporting": 652}


def bus(agent: str) -> list[tuple[int, int]]:
    y = AGENT_Y[agent] + 48
    return [] if y == 384 else [(600, 384), (600, y)]


AGENTS = Diagram("ep01_agent_decomposition", "Contoso Pharma platform - orchestrator and specialised agents", 1560, 830,
    groups=[Group("ep1", "Built today", 300, 300, 250, 210, "ml", 2),
            Group("agents", "Specialised agents", 640, -10, 300, 840, "agent", 1),
            Group("data", "Enterprise data", 1090, -10, 300, 840, "data", 1)],
    nodes=[Node("user", "Business user", "users", 40, 336, 0, "R&D, finance, leaders"),
           Node("orch", "Orchestrator", "txt:ORC", 340, 336, 0, "intent classifier"),
           Node("research", "Research agent", "txt:RES", 705, 20, 1, "papers, lab reports", .1),
           Node("clinical", "Clinical agent", "txt:CLN", 705, 178, 1, "trial metadata", .3),
           Node("finance", "Finance agent", "txt:FIN", 705, 336, 1, "budgets, spend", .5),
           Node("compliance", "Compliance agent", "txt:CMP", 705, 494, 1, "policies, regulations", .7),
           Node("reporting", "Reporting agent", "txt:RPT", 705, 652, 1, "monthly reports", .9),
           Node("docs", "Research docs", "storage", 1155, 20, 1, "Data Lake Gen2", 1.1),
           Node("trials", "Clinical trials", "sql", 1155, 178, 1, "Azure SQL", 1.2),
           Node("fin", "Finance data", "sql", 1155, 336, 1, "budgets, POs, actuals", 1.3),
           Node("policy", "Policy index", "aisearch", 1155, 494, 1, "Azure AI Search", 1.4),
           Node("bi", "Reports", "databricks", 1155, 652, 1, "Databricks", 1.5)],
    edges=[Edge("user", "orch", 0, "question", "user")] +
          [Edge("orch", a, 1, kind="agent", d=.2 * (i + 1), via=bus(a)) for i, a in enumerate(AGENT_Y)] +
          [Edge(a, dta, 1, kind="data", d=1.2 + .1 * i) for i, (a, dta) in
           enumerate(zip(AGENT_Y, ["docs", "trials", "fin", "policy", "bi"]))])

ARCH = Diagram("ep01_azure_architecture", "Contoso Pharma intelligence platform - Azure reference architecture",
               1560, 740,
    groups=[Group("exp", "Experience", 0, 30, 230, 440, "user", 0),
            Group("gw", "Gateway & apps", 255, 30, 235, 440, "app", 0),
            Group("foundry", "Microsoft Foundry", 510, 30, 620, 215, "llm", 1),
            Group("ml", "ML platform", 510, 260, 230, 210, "ml", 2),
            Group("data", "Data", 770, 260, 780, 210, "data", 2),
            Group("mon", "Monitoring", 1160, 30, 390, 215, "monitor", 4),
            Group("sec", "Security & identity", 255, 500, 875, 220, "security", 3)],
    nodes=[Node("users", "Users", "users", 30, 75, 0, "Entra ID sign-in"),
           Node("web", "Web app", "webapp", 30, 290, 0, "React / Streamlit", .2),
           Node("apim", "API Management", "apim", 287, 290, 0, "AI gateway", .4),
           Node("aca", "Container Apps", "aca", 287, 75, 0, "FastAPI services", .6),
           Node("aoai", "Azure OpenAI", "openai", 525, 75, 1, "chat + embeddings"),
           Node("fdy", "Foundry project", "foundry", 735, 75, 1, "agents, evals, tracing", .2),
           Node("cs", "Content Safety", "contentsafety", 945, 75, 1, "filters, prompt shields", .4),
           Node("aml", "Azure ML", "aml", 540, 300, 2, "train, registry, serve"),
           Node("adls", "Data Lake Gen2", "storage", 785, 300, 2, "documents, history", .2),
           Node("dbx", "Databricks", "databricks", 975, 300, 2, "data engineering", .4),
           Node("sql", "Azure SQL", "sql", 1165, 300, 2, "finance tables", .6),
           Node("srch", "AI Search", "aisearch", 1360, 300, 2, "vector + hybrid", .8),
           Node("mon", "Azure Monitor", "monitor", 1180, 75, 4, "logs, metrics"),
           Node("ai", "App Insights", "appinsights", 1365, 75, 4, "traces, latency", .2),
           Node("entra", "Microsoft Entra ID", "entra", 280, 540, 3, "users, RBAC"),
           Node("mi", "Managed identity", "mi", 490, 540, 3, "no passwords", .2),
           Node("kv", "Key Vault", "keyvault", 700, 540, 3, "secrets, keys", .4),
           Node("pe", "Private endpoints", "privateendpoint", 910, 540, 3, "no public access", .6)],
    edges=[Edge("users", "web", 0, kind="user"), Edge("web", "apim", 0, kind="app", d=.6),
           Edge("apim", "aca", 0, kind="app", d=.9), Edge("aca", "aoai", 1, "", "llm", .5),
           Edge("aca", "aml", 2, "", "ml", 1.0, via=[(500, 123), (500, 348)]), Edge("aml", "adls", 2, "", "data", 1.2),
           Edge("dbx", "adls", 2, "", "data", 1.3)])

MLOPS = Diagram("ep01_mlops_lifecycle", "Model lifecycle on Azure Machine Learning (MLOps)", 1560, 620,
    groups=[Group("ws", "Azure Machine Learning workspace", 230, 0, 1030, 400, "ml", 0)],
    nodes=[Node("data", "Data Lake Gen2", "storage", 0, 150, 0, "project history"),
           Node("train", "Training job", "aml", 270, 150, 0, "managed compute", .3),
           Node("mlflow", "MLflow tracking", "txt:MLF", 520, 150, 1, "params, metrics"),
           Node("reg", "Model registry", "txt:REG", 770, 150, 1, "overrun-risk v1", .3),
           Node("online", "Online endpoint", "aml", 1060, 40, 2, "real-time API"),
           Node("batch", "Batch endpoint", "aml", 1060, 230, 2, "nightly scoring", .2),
           Node("monitor", "Monitoring", "monitor", 1340, 150, 2, "drift, latency", .4),
           Node("retrain", "Retrain trigger", "txt:RE", 650, 440, 2, "new data or drift", .6)],
    edges=[Edge("data", "train", 0, kind="data", d=.5), Edge("train", "mlflow", 1, kind="ml", d=.1),
           Edge("mlflow", "reg", 1, kind="ml", d=.4), Edge("reg", "online", 2, kind="ml", d=.1),
           Edge("reg", "batch", 2, kind="ml", d=.3), Edge("online", "monitor", 2, kind="monitor", d=.5),
           Edge("batch", "monitor", 2, kind="monitor", d=.6), Edge("monitor", "retrain", 2, kind="monitor", d=.9, via=[(1425, 488)]),
           Edge("retrain", "train", 2, kind="monitor", d=1.2, via=[(355, 488)])])

SEQ = Sequence("ep01_request_sequence", "Request flow - 'Is Project Alpha at risk of going over budget?'",
    [("user", "Finance manager", "user"), ("apim", "API Management", "app"), ("api", "FastAPI on Container Apps", "app"),
     ("intent", "Intent model", "ml"), ("risk", "Risk model", "ml"), ("aoai", "Azure OpenAI", "llm")],
    [("user", "apim", "POST question + Entra ID token", 0, False), ("apim", "api", "validated request", 0, False),
     ("api", "intent", "classify intent", 1, False), ("intent", "api", "finance (0.97)", 1, True),
     ("api", "risk", "predict overrun risk", 2, False), ("risk", "api", "0.95 -> HIGH", 2, True),
     ("api", "aoai", "explain for a business user", 3, False), ("aoai", "api", "plain-English explanation", 3, True),
     ("api", "user", "answer + evidence", 3, True)], w=1600, gap=66)

DIAGRAMS = [AGENTS, ARCH, MLOPS, SEQ]

# ---------------------------------------------------------------- shared snippets
SYN = snippet("pfip/data/synthetic.py", "phase = rng.choice(PHASES, size=n_rows", "overrun = (rng.uniform")
TRAIN = (snippet("pfip/ml/train_overrun.py", "def build_pipeline", "return Pipeline") + "\n\n" +
         snippet("pfip/ml/train_overrun.py", "candidates = {", "print(f\"validation ROC-AUC"))
INTENT = (snippet("pfip/ml/train_intent.py", "def build_pipeline", "])") + "\n\n" +
          snippet("pfip/ml/train_intent.py", "# 2) Group split", "macro_f1 = "))
PRED = snippet("pfip/inference/predictor.py", "class OverrunRiskPredictor", "model_version=self._version)")
SCHEMA = snippet("pfip/inference/schemas.py", "class ProjectSnapshot", "enrollment_delay_weeks")
API = snippet("pfip/api/main.py", "@asynccontextmanager", "return models[\"intent\"]")
LLM = snippet("pfip/llm/azure_llm.py", "def build_client", "return response.output_text")
LLM_SHORT = "\n".join(x for x in LLM.splitlines() if not x.startswith(("    return (f\"Project", "            f\"Pre",
                                                                       "            f\"Risk", "            \"Expl")))

SAMPLE = [["Phase II", "Vaccines", "26.0", "1.55", "3", "0.26", "8.4", "<b class='c-red'>1</b>"],
          ["Phase I", "Respiratory", "19.1", "1.19", "1", "0.33", "3.4", "<b class='c-green'>0</b>"],
          ["Phase III", "Vaccines", "185.1", "0.85", "3", "0.39", "2.2", "<b class='c-green'>0</b>"],
          ["Phase II", "Neuroscience", "50.3", "0.74", "3", "0.43", "8.6", "<b class='c-green'>0</b>"]]

LIKE = "M1 21h4V9H1v12zm22-11c0-1.1-.9-2-2-2h-6.31l.95-4.57.03-.32c0-.41-.17-.79-.44-1.06L14.17 1 7.59 7.59C7.22 7.95 7 8.45 7 9v10c0 1.1.9 2 2 2h9c.83 0 1.54-.5 1.84-1.22l3.02-7.05c.09-.23.14-.47.14-.73v-2z"
BELL = "M12 22c1.1 0 2-.9 2-2h-4c0 1.1.89 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.63 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z"
CHAT = "M21.99 4c0-1.1-.89-2-1.99-2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h14l4 4-.01-18z"
SHARE = "M18 16.08c-.76 0-1.44.3-1.96.77L8.91 12.7c.05-.23.09-.46.09-.7s-.04-.47-.09-.7l7.05-4.11c.54.5 1.25.81 2.04.81 1.66 0 3-1.34 3-3s-1.34-3-3-3-3 1.34-3 3c0 .24.04.47.09.7L8.04 9.81C7.5 9.31 6.79 9 6 9c-1.66 0-3 1.34-3 3s1.34 3 3 3c.79 0 1.5-.31 2.04-.81l7.12 4.16c-.05.21-.08.43-.08.65 0 1.61 1.31 2.92 2.92 2.92 1.61 0 2.92-1.31 2.92-2.92s-1.31-2.92-2.92-2.92z"


def svg(path: str, size: int = 64, color: str = "#fff") -> str:
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}"><path d="{path}" fill="{color}"/></svg>'


def yt_button(step, d, path, label, bg, anim="pop"):
    return rv(step, f'{svg(path, 46)}<span>{label}</span>', anim=anim, d=d,
              style=f"display:flex;align-items:center;gap:14px;padding:18px 30px;border-radius:999px;background:{bg};"
                    "font-size:32px;font-weight:800;box-shadow:0 20px 50px rgba(0,0,0,.4)")


def qa_list(qs, first_step):
    items = ""
    for i, (q, a) in enumerate(qs):
        items += rv(first_step + i, f'<div class="row" style="gap:22px;align-items:flex-start">{badge(str(i + 1))}'
                    f'<div><div style="font-size:29px;font-weight:800;margin-bottom:6px">{q}</div>'
                    f'<div style="font-size:23px;color:#cfe0ff;line-height:1.38">{a}</div></div></div>',
                    anim="slideL", style="margin-bottom:22px")
    return items


def portrait(size, step=0, d=0.0):
    return rv(step, f'<div style="position:relative;width:{size}px;height:{size}px">'
                    f'<div style="position:absolute;inset:-12px;border-radius:50%;background:conic-gradient(#50e6ff,#0078d4,#a78bfa,#50e6ff);'
                    f'box-shadow:0 0 80px rgba(80,230,255,.55)"></div><img src="{(REPO / "video/assets/avatar_round.png").as_uri()}" '
                    f'style="position:absolute;inset:0;width:100%;height:100%;border-radius:50%;border:8px solid #081229;background:#fff"></div>',
              anim="zoomIn", d=d)


# ---------------------------------------------------------------- scenes
SCENES: list[Scene] = []
add = SCENES.append

add(Scene("title", "Welcome", chapter="Welcome", body=f"""
<div class="row" style="height:100%;align-items:center;gap:90px">
 <div style="flex:1">
  {rv(0, '<div class="kicker">Series 1 &middot; Episode 1</div>', anim='fadeIn')}
  {rv(0, '<div class="h1" style="font-size:92px">From Business Problem<br><span class="grad">to AI Architecture</span></div>', anim='slideL', d=.2)}
  {rv(0, '<div class="lead" style="font-size:34px">AI &middot; ML &middot; GenAI fundamentals &middot; Classification &middot; Inference &middot; Azure AI architecture</div>', d=.6)}
  {rv(1, '<div style="margin-top:34px">' + ''.join(f'<span class="tag" style="font-size:24px">{t}</span>' for t in ['Python', 'Microsoft Azure', 'Microsoft Foundry', 'Azure OpenAI', 'Azure Machine Learning', 'FastAPI', 'scikit-learn']) + '</div>', anim='fadeUp')}
  {rv(2, '<div class="row" style="margin-top:40px;gap:22px;align-items:center">' + ic('openai', 70) + ic('foundry', 70) + ic('aml', 70) + ic('aisearch', 70) + ic('aca', 70) + '<span class="muted" style="font-size:26px">&nbsp;One platform. Every episode builds on it.</span></div>')}
 </div>
 {portrait(440, 0, .3)}
</div>""", says=[
    "Welcome to Enterprise Generative AI and Agentic AI on Azure. This is episode one: from business problem to AI architecture.",
    "In this series, we build one complete, enterprise-style application, step by step, with Python and Microsoft Azure. Every episode adds a new capability to the same platform, so the ideas connect and build on each other.",
    "If you are an architect, a developer, or a technology leader who wants to truly understand how generative AI and AI agents work in the enterprise, you're in the right place. Let's get started."], avatar=False))

OV = [("Purpose", "Build the mental model you need before LLMs, RAG and agents.", "accent"),
      ("Business case", "Contoso Pharma: one view across R&amp;D and finance.", ""),
      ("Fundamentals", "AI, ML, deep learning, GenAI, classification, inference.", ""),
      ("Azure architecture", "Foundry, Azure OpenAI, Azure ML, AI Search, security.", ""),
      ("Python build", "Train, evaluate and serve two classifiers with FastAPI.", ""),
      ("Interview prep", "15 questions, from beginner to architect.", "")]
add(Scene("overview", "01 &middot; Overview", chapter="Overview and purpose", body=f"""
{heading(0, 'Overview', 'What this video gives you')}
<div class="grid3" style="margin-top:20px">{''.join(card(min(i, 5), t, x, icon=badge(str(i + 1)), accent=bool(a)) for i, (t, x, a) in enumerate(OV))}</div>""",
    says=[
    "First, the overview. What is this video for? Its purpose is simple: to give you a clear mental model of how enterprise AI systems are designed, before we touch large language models, retrieval, or agents in later episodes.",
    "We start by defining the business problem, because every good AI system starts with a business question, not with a model.",
    "Then we cover the fundamentals: artificial intelligence, machine learning, deep learning, and generative AI, plus two ideas you will use in every episode: classification and inference.",
    "Next, we map those ideas to Azure: Microsoft Foundry, Azure OpenAI, Azure Machine Learning, Azure AI Search, and the security services around them.",
    "Then we write real Python. We train, evaluate, and serve two classifiers through a FastAPI service, and every number you see on screen comes from actually running that code.",
    "And we finish with fifteen interview questions, from beginner to architect level."]))

ROAD = [("01", "Foundations", "Business case, AI fundamentals, classification, inference, Azure architecture", True),
        ("02", "Chunking &amp; embeddings", "Turn research documents into searchable vectors", False),
        ("03", "RAG &amp; evaluation", "Grounded answers with Azure AI Search, measured with evaluations", False),
        ("04", "Agentic AI &amp; MCP", "Specialised agents, tools and the Model Context Protocol", False)]
road_html = ''.join(rv(0 if i == 0 else 1, f'<div class="card {"accent" if cur else ""}" style="height:100%"><div class="badge" style="background:{"#0078d4" if cur else "rgba(255,255,255,.08)"};margin-bottom:16px">EPISODE {n}</div><h3>{t}</h3><p>{x}</p></div>', anim="slideL", d=.25 * i) for i, (n, t, x, cur) in enumerate(ROAD))
add(Scene("roadmap", "01 &middot; Overview", body=f"""
{heading(0, 'How the series connects', 'One platform, built layer by layer')}
<div class="grid4" style="margin-top:30px;height:430px">{road_html}</div>
{rv(1, '<div class="bar-h" style="margin-top:36px;height:14px"></div>', anim="wipeR", d=1.0)}""", says=[
    "Here is how this episode connects to the rest of the series. Today we lay the foundation: the business case, the data, the first models, and the Azure architecture.",
    "Episode two turns documents into chunks and embeddings, so the platform can search research by meaning. Episode three uses that search to build retrieval augmented generation, with proper evaluation. And episode four adds agents and the Model Context Protocol, so specialised agents can work together."]))

add(Scene("business", "01 &middot; Business use case", chapter="Business use case: Contoso Pharma", body=f"""
{heading(0, 'Business use case', 'Meet Contoso Pharma <span class="muted" style="font-size:30px;-webkit-text-fill-color:#9fb3d9">(fictional, synthetic data)</span>')}
<div class="grid3" style="margin-top:18px">
 {card(1, '16 R&amp;D projects', 'From discovery to Phase III trials: papers, lab reports and clinical study documents.', icon=ic('storage', 64))}
 {card(2, 'Finance data', 'Budgets, purchase orders, vendor invoices, forecasts and actuals in finance systems and spreadsheets.', icon=ic('sql', 64), d=0)}
 {card(3, 'The gap', 'Real questions need both. Today answers take analysts days of searching and spreadsheet work.', icon=badge('!', '#ff6b6b'), accent=True)}
</div>
{rv(3, '<div class="lead" style="margin-top:34px;font-size:34px">&ldquo;Is <b class="c-cyan">Project Alpha</b> on track scientifically &mdash; and can we afford it?&rdquo;</div>', d=.6)}""",
    says=[
    "Now, the business use case. Meet Contoso Pharma, a fictional pharmaceutical company. All the data in this series is synthetic, so you can run everything safely.",
    "Contoso runs sixteen research projects, from early discovery to Phase Three clinical trials. Its scientific knowledge lives in research papers, lab reports, and clinical study documents.",
    "Its financial data lives somewhere else: budgets, purchase orders, vendor invoices, and monthly forecasts, in finance systems and spreadsheets.",
    "The problem is that the important questions need both. Is Project Alpha on track scientifically, and can we afford it? Today, answering that takes analysts days of searching and spreadsheet work."]))

RD = ["Scientific papers", "Research reports", "Clinical study docs", "Trial metadata", "Drug development reports", "Lab reports", "Project information", "Regulatory guidelines"]
FIN = ["R&amp;D budgets", "Transactions", "Vendor invoices", "Purchase orders", "Project expenses", "Forecasts", "Budget vs actual", "Cost centres", "Financial policies"]
QS = ["Summarise the research findings of Project Alpha", "What is the budget variance for Project Alpha?", "Which projects are exceeding their budgets?", "Combine research progress and spend into one project view"]
add(Scene("data", "01 &middot; Business use case", body=f"""
{heading(0, 'The data', 'Two worlds that need to talk')}
<div class="grid2" style="margin-top:10px">
 {rv(0, '<div class="card" style="min-height:300px"><h3 class="c-green">R&amp;D &mdash; mostly unstructured text</h3>' + ''.join(f'<span class="tag" style="color:#5ad48a;border-color:#5ad48a55;background:#5ad48a18">{t}</span>' for t in RD) + '</div>', anim='slideL', d=.4)}
 {rv(1, '<div class="card" style="min-height:300px"><h3 class="c-amber">Finance &mdash; mostly structured tables</h3>' + ''.join(f'<span class="tag" style="color:#ffb900;border-color:#ffb90055;background:#ffb90018">{t}</span>' for t in FIN) + '</div>', anim='slideR')}
</div>
<div style="margin-top:30px">{bullets(QS, 2, same_step=True, size=29)}</div>""", says=[
    "Let's make the data concrete. On the research side we have scientific papers, research reports, clinical study documents, trial metadata, drug development reports, lab results, and regulatory guidelines. Most of this is unstructured text.",
    "On the finance side we have R and D budgets, transactions, vendor invoices, purchase orders, project expenses, forecasts, budget versus actual, cost centres, and financial policies. Most of this is structured, in tables.",
    "And here are the kinds of questions business users ask. Summarise the findings of Project Alpha. What is its budget variance? Which projects are exceeding their budgets? And combine research progress with spending, to give one view of each project."]))

add(Scene("agents", "01 &middot; Business use case", body=f"""
{heading(0, 'Divide the work', 'An orchestrator and specialised agents')}
<div style="margin:0 0 0 150px">{to_html(AGENTS, scale=.84)}</div>""", says=[
    "One model cannot do all of this well. So we design the platform the way you would design a team. A user asks a question, and an orchestrator decides who should handle it.",
    "Behind the orchestrator are specialised agents: a research agent for scientific documents, a clinical agent for trial data, a finance agent for budgets and spend, a compliance agent for policies and regulations, and a reporting agent that produces summaries. Each agent owns its own data.",
    "This is the target design for the whole series. And notice the very first decision the orchestrator makes: what kind of question is this? That is a classification problem, and it is exactly what we build today."]))

add(Scene("ep1build", "01 &middot; Business use case", body=f"""
{heading(0, 'What we build today', 'Two models, one API, one LLM explanation')}
<div class="grid3" style="margin-top:24px">
 {card(0, 'Intent classifier', 'Reads a question and routes it to the right agent: research, clinical, finance, compliance or reporting.', icon=ic('aml', 64), d=.5)}
 {card(1, 'Overrun risk classifier', 'Reads a project&rsquo;s spending pattern and predicts if it will finish &gt;10% over budget.', icon=ic('aml', 64))}
 {card(2, 'Served &amp; explained', 'FastAPI inference service, plus Azure OpenAI to explain the result in plain English.', icon=ic('openai', 64), accent=True)}
</div>
{rv(2, '<div class="lead" style="margin-top:40px">Predictive ML <b class="c-cyan">+</b> Generative AI &mdash; the most common enterprise AI pattern.</div>', d=.8)}""", says=[
    "So in this episode we build two machine learning models. The first is an intent classifier, which reads a question and decides which agent should answer it.",
    "The second is a budget overrun risk classifier. It looks at a project's spending pattern and predicts whether the project will finish more than ten percent over budget.",
    "We serve both models through an API, and use a large language model on Azure to explain the result in plain English. That combination, predictive machine learning plus generative AI, is a pattern you will see again and again in the enterprise."]))

RINGS = [("Artificial Intelligence", 760, "#0078d4", "Software that performs tasks we associate with human intelligence"),
         ("Machine Learning", 590, "#00c2b2", "Learns rules from data instead of hand-written code"),
         ("Deep Learning", 420, "#a78bfa", "Neural networks with many layers"),
         ("Generative AI", 250, "#ff7ab8", "Creates new content: text, code, images")]
rings = ''.join(rv(i, f'<div style="position:absolute;left:{380 - s / 2}px;top:{400 - s / 2}px;width:{s}px;height:{s}px;border-radius:50%;border:3px solid {c};background:{c}22;display:flex;justify-content:center;padding-top:{24 if i < 3 else 95}px;font-weight:800;font-size:{26 if i < 3 else 28}px">{n}</div>', anim="zoomIn") for i, (n, s, c, _) in enumerate(RINGS))
ring_txt = ''.join(rv(i, f'<div class="row" style="align-items:center;margin-bottom:34px"><span class="num" style="background:{c}">{i + 1}</span><div><div style="font-size:32px;font-weight:800">{n}</div><div class="muted" style="font-size:25px">{t}</div></div></div>', anim="slideR", d=.3) for i, (n, _, c, t) in enumerate(RINGS))
add(Scene("aiml", "02 &middot; Fundamentals", chapter="Fundamentals: AI, ML, deep learning, GenAI", body=f"""
<div class="row" style="height:100%"><div style="position:relative;width:780px;height:820px">{rings}</div>
<div style="flex:1;padding-top:120px">{rv(0, '<div class="kicker">Fundamentals</div>', anim='fadeIn')}{ring_txt}</div></div>""", says=[
    "Now the fundamentals. Artificial intelligence is the broad goal: software that performs tasks we normally associate with human intelligence, like understanding language, recognising patterns, or making decisions.",
    "Machine learning is one way to achieve AI. Instead of writing the rules by hand, we give the computer examples, and it learns the rules from data.",
    "Deep learning is machine learning with neural networks of many layers. It works especially well on unstructured data such as text, images, and audio.",
    "And generative AI uses very large deep learning models to create new content: text, code, images, and summaries. Large language models, such as the GPT models available through Azure OpenAI, are generative AI models."]))


def flow(step, items, colors, d0=0.0):
    out = ""
    for i, (t, c) in enumerate(zip(items, colors)):
        out += rv(step, f'<div style="padding:22px 30px;border-radius:18px;border:2px solid {c};background:{c}22;font-size:30px;font-weight:800;min-width:220px;text-align:center">{t}</div>', anim="pop", d=d0 + .25 * i)
        if i < len(items) - 1:
            out += rv(step, '<div style="font-size:48px;color:#50e6ff">&rarr;</div>', anim="fadeIn", d=d0 + .25 * i + .15)
    return f'<div class="row" style="align-items:center;gap:22px">{out}</div>'


add(Scene("mlshift", "02 &middot; Fundamentals", body=f"""
{heading(0, 'The mindset shift', 'Programming vs machine learning')}
{rv(0, '<div class="kicker" style="margin-top:20px">Traditional programming</div>', anim='fadeIn')}
{flow(0, ['Rules', 'Data', 'Program', 'Answers'], ['#ffb900', '#5ad48a', '#3aa0ff', '#50e6ff'], .3)}
{rv(0, '<div class="muted" style="font-size:24px;margin:14px 0 30px;font-family:JetBrains Mono">if spend &gt; budget: alert()</div>', d=1.2)}
{rv(1, '<div class="kicker">Machine learning</div>', anim='fadeIn')}
{flow(1, ['Data', 'Known answers', 'Training', 'Model (rules)'], ['#5ad48a', '#50e6ff', '#00c2b2', '#ff7ab8'], .3)}
{rv(2, '<div class="lead" style="margin-top:36px">Overruns depend on <b class="c-cyan">burn rate, change orders, contractor spend, trial delays</b> &mdash; interacting. A model learns that from history.</div>')}""",
    says=[
    "Here is the key mindset shift. In traditional programming, a developer writes rules, the program applies them to data, and produces answers. For example: if spend is more than budget, raise an alert.",
    "In machine learning, we flip it. We provide data, plus the known answers from the past, and the training algorithm produces the rules for us. Those learned rules are called a model.",
    "This matters because real business signals are messy. Budget overruns depend on burn rate, change orders, contractor spend, and trial delays, all interacting. Hand-written rules miss those patterns; a model can learn them from history."]))

add(Scene("mltypes", "02 &middot; Fundamentals", body=f"""
{heading(0, 'Types of machine learning', 'How models learn')}
<div class="grid2" style="margin-top:10px">
 {card(0, 'Supervised', 'Learns from labelled examples. Classification and regression. <b class="c-cyan">Used today.</b>', icon=badge('S'), accent=True, d=.4)}
 {card(1, 'Unsupervised', 'Finds structure without labels: clustering similar invoices, spotting unusual expenses.', icon=badge('U', '#00c2b2'))}
 {card(2, 'Reinforcement', 'Learns from rewards by trial and error. Human feedback variants help align chat models.', icon=badge('R', '#a78bfa'))}
 {card(3, 'Self-supervised', 'How LLMs are pre-trained: predict hidden or next tokens across huge text corpora. No human labels.', icon=badge('SS', '#ff7ab8'))}
</div>""", says=[
    "There are a few types of machine learning. Supervised learning learns from labelled examples, where we know the correct answer. That is what we use today.",
    "Unsupervised learning finds structure without labels. For example, grouping similar invoices, or spotting unusual expenses.",
    "Reinforcement learning learns from rewards, by trial and error. A variant that learns from human feedback is used to align chat models with human preferences.",
    "And self-supervised learning is how large language models are pre-trained. The model learns to predict missing or next words across a huge amount of text, so no human labels are needed."]))

add(Scene("clsreg", "02 &middot; Fundamentals", body=f"""
{heading(0, 'Supervised learning', 'Classification vs regression')}
{table(['', 'Classification', 'Regression'], [['Predicts', 'A category (label)', 'A number'], ['Examples', 'finance vs research &middot; overrun vs on budget &middot; fraud vs not', 'next month&rsquo;s spend &middot; final trial cost &middot; days to milestone'], ['Output', 'Label + probability', 'Continuous value'], ['Metrics', 'Precision, recall, F1, ROC-AUC', 'MAE, RMSE, R&sup2;']], 0, row_steps=[0, 1, 2, 2], style='margin-top:20px')}
{rv(2, '<div class="grid2" style="margin-top:34px"><div class="card accent"><h3>Intent routing</h3><p>Multi-class: 5 labels</p></div><div class="card accent"><h3>Overrun risk</h3><p>Binary: yes / no + probability</p></div></div>', d=.6)}""",
    says=[
    "Within supervised learning, there are two main problem types. Classification predicts a category: finance or research, overrun or on budget, fraud or not fraud.",
    "Regression predicts a number: next month's spend, the final cost of a trial, or the days until a milestone.",
    "Both of our models are classifiers. Intent routing is multi-class, with five possible labels. Overrun risk is binary, yes or no, and the model also returns a probability, which is often more useful to the business than the label itself."]))

add(Scene("splits", "02 &middot; Fundamentals", body=f"""
{heading(0, 'Training data', 'Features, labels and data splits')}
{table(['phase', 'area', 'budget $M', 'burn rate', 'change orders', 'CRO share', 'delay (wks)', '<span class="c-amber">overrun</span>'], SAMPLE, 0, style='font-size:23px')}
{rv(0, '<div class="row" style="margin-top:14px;justify-content:space-between;font-size:24px"><span class="c-cyan">&larr; features (inputs) &rarr;</span><span class="c-amber">label (answer)</span></div>', d=1.0)}
{rv(1, '<div class="row" style="margin-top:34px;gap:0;height:84px;font-size:26px;font-weight:800"><div style="flex:70;background:#0078d4;display:grid;place-items:center;border-radius:14px 0 0 14px">Train 70% &middot; 2,100 rows</div><div style="flex:15;background:#00c2b2;display:grid;place-items:center">Validate 15%</div><div style="flex:15;background:#a78bfa;display:grid;place-items:center;border-radius:0 14px 14px 0">Test 15%</div></div>', anim='wipeR')}
{rv(2, '<div class="lead" style="margin-top:30px">Never grade a model on the questions it memorised: <b class="c-cyan">the test set stays unseen.</b></div>')}""",
    says=[
    "Let's look at the training data. Each row is a historical project snapshot. The columns that describe the project, like phase, burn rate, change orders, and contractor spend share, are called features. The column we want to predict, overrun, is called the label.",
    "We split the data into three parts. Seventy percent for training, where the model learns. Fifteen percent for validation, where we compare models and tune settings. And fifteen percent for testing, which we use only once, at the end, to estimate real-world performance.",
    "If you test on the data you trained on, you are grading a student with the exact questions they memorised. The test set must stay unseen."]))

add(Scene("params", "02 &middot; Fundamentals", body=f"""
{heading(0, 'Key vocabulary', 'Parameters, hyperparameters, overfitting')}
<div class="grid3" style="margin-top:20px">
 {card(0, 'Parameters', 'Learned during training. Logistic regression: one weight per feature. LLMs: billions of weights.', icon=badge('P'), d=.4)}
 {card(1, 'Hyperparameters', 'Chosen before training: number of trees, regularisation strength, learning rate.', icon=badge('H', '#00c2b2'))}
 {card(2, 'Over / underfitting', 'Overfit: memorises training data, fails on new data. Underfit: too simple. Validation detects both.', icon=badge('!', '#ff6b6b'), accent=True)}
</div>""", says=[
    "Two terms you'll hear constantly. Parameters are the values a model learns during training. In logistic regression, that's one weight per feature. In a large language model, it's billions of weights.",
    "Hyperparameters are settings we choose before training, such as the number of trees in a random forest, the regularisation strength, or the learning rate.",
    "And the main risk is overfitting: a model that memorises the training data but fails on new data. Underfitting is the opposite: a model too simple to capture the pattern. Validation data is how we detect both."]))

add(Scene("metrics", "02 &middot; Fundamentals", body=f"""
{heading(0, 'Evaluation', 'Is the classifier any good?')}
<div class="row" style="gap:50px;margin-top:6px">
 {image(0, REPO / 'reports/ep01_confusion_matrix.png', style='width:620px;border-radius:18px;background:#fff;padding:10px', d=.3)}
 <div style="flex:1">{bullets(['<b>Accuracy</b> &mdash; share of all predictions that are correct', '<b>Precision</b> &mdash; of projects we flagged, how many really overran?', '<b>Recall</b> &mdash; of real overruns, how many did we catch?', '<b>F1</b> &mdash; balance of precision and recall', '<b>ROC-AUC</b> &mdash; how well risky projects rank above safe ones'], 1, same_step=False, size=28)}</div>
</div>""", says=[
    "How do we know if a classifier is good? We start with the confusion matrix. It counts correct and incorrect predictions for each class on the test set.",
    "Accuracy is the share of all predictions that are correct. But when classes are imbalanced, accuracy can mislead.",
    "So we also use precision: of the projects we flagged, how many really overran?",
    "And recall: of the projects that really overran, how many did we catch?",
    "F1 combines precision and recall into a single number.",
    "And ROC AUC measures how well the model ranks risky projects above safe ones, across every possible threshold. For budget risk, finance usually prefers high recall: missing a real overrun costs more than reviewing a false alarm."]))

add(Scene("inference", "02 &middot; Fundamentals", chapter="Classification and inference", body=f"""
{heading(0, 'Inference', 'Training learns. Inference predicts.')}
<div class="grid2" style="margin-top:14px">
 {card(0, 'Training', 'Learns from historical data. Expensive, occasional, offline. Produces model weights.', icon=badge('T', '#00c2b2'), d=.4)}
 {card(0, 'Inference', 'Applies the trained model to new, unseen data. Happens constantly in production.', icon=badge('I'), accent=True, d=.8)}
</div>
{rv(1, '<div class="lead" style="margin:28px 0 8px">Inference is a production API: <b class="c-cyan">fast, reliable, secure, monitored.</b></div>')}
<div class="grid2" style="margin-top:18px">
 {card(2, 'Online (real-time)', 'One request at a time, low latency, behind an API. Example: a user asks about Project Alpha.', icon=ic('aca', 56))}
 {card(2, 'Batch', 'Many records at once, on a schedule, lowest cost per prediction. Example: nightly portfolio scoring.', icon=ic('functions', 56), d=.3)}
</div>""", says=[
    "Now, inference. Training is when the model learns from historical data. It's expensive, and it happens occasionally. Inference is when we use the trained model to make a prediction on new data it has never seen.",
    "Inference happens all the time: every time a user asks a question, or a nightly job scores the project portfolio. So inference must be fast, reliable, secure, and monitored, like any production API.",
    "There are two inference patterns. Online, or real-time, inference answers one request at a time with low latency, through an API. Batch inference scores many records at once, on a schedule, and is cheaper per prediction. We'll measure both."]))

GEN = [("Foundation model", "Pre-trained on broad data, adapted to many tasks", 0), ("Tokens", "Word pieces the model reads and writes; you pay per token", 0),
       ("LLM vs SLM", "Large: broad reasoning. Small: faster, cheaper, focused", 1), ("Multimodal", "Text together with images or audio", 1),
       ("Context window", "How many tokens one request can consider", 2), ("Temperature", "Controls randomness of the output", 2),
       ("Hallucination", "Fluent but unsupported content; fix with grounding", 2), ("Embeddings", "Vectors that capture meaning; power search and RAG", 3)]
add(Scene("genai", "02 &middot; Fundamentals", chapter="Generative AI vocabulary", body=f"""
{heading(0, 'Generative AI vocabulary', 'Terms you will need next')}
<div class="grid4" style="margin-top:14px">{''.join(card(s, t, x, d=.15 * (i % 4), accent=(t == 'Embeddings'), style='padding:22px 24px') for i, (t, x, s) in enumerate(GEN))}</div>""", says=[
    "Let's finish the fundamentals with the generative AI vocabulary you'll need in the coming episodes. A foundation model is a large model pre-trained on broad data, that can be adapted to many tasks. Models read and write text as tokens, which are pieces of words, and you pay per token.",
    "Large language models have billions of parameters and broad reasoning skills. Small language models are compact, cheaper, and faster, and often good enough for focused tasks. Multimodal models handle text together with images or audio.",
    "The context window is how many tokens the model can consider in one request. Temperature controls randomness. And hallucination is when a model produces fluent but unsupported content, which is why we will ground answers in our own documents with retrieval.",
    "Embeddings turn text into vectors of numbers that capture meaning, so similar ideas sit close together. They power semantic search and RAG, and they are the focus of episode two."]))

add(Scene("mlvsgen", "02 &middot; Fundamentals", body=f"""
{heading(0, 'Choosing the right tool', 'Classic ML or generative AI?')}
{table(['', 'Classic ML', 'Generative AI (LLM)'], [['Best for', 'Structured, tabular predictions', 'Language: understand, summarise, explain'], ['Speed / cost', 'Milliseconds, very cheap', 'Hundreds of ms to seconds, pay per token'], ['Explainability', 'High (weights, features)', 'Lower; needs grounding and evaluation'], ['In our platform', 'Overrun risk, intent routing', 'Explanations, summaries, agents']], 0, row_steps=[0, 0, 0, 1], style='margin-top:20px')}""",
    says=[
    "So when should you use classic machine learning, and when should you use generative AI? Use classic models for structured, tabular predictions with clear labels. They are fast, cheap, and explainable.",
    "Use generative AI for language: understanding questions, summarising documents, and explaining results. In practice, the best enterprise systems combine both, and that's exactly what our platform does."]))

add(Scene("arch", "03 &middot; Architecture", chapter="Azure AI architecture", body=f"""
{rv(0, '<div class="kicker">Azure reference architecture</div>', anim='fadeIn')}
<div style="margin-top:6px">{to_html(ARCH, scale=.95)}</div>""", says=[
    "Now let's map everything to Azure. Users reach the platform through a web application. Every call passes through Azure API Management, the gateway that handles authentication, rate limits, and token quotas for AI traffic. Our Python services run on Azure Container Apps, a serverless container platform.",
    "Generative AI capabilities come from Microsoft Foundry, Microsoft's unified platform for models, agents, evaluations, and tracing. Through it we use Azure OpenAI models for language tasks, and Azure AI Content Safety to filter harmful content and prompt attacks.",
    "Our classic models are trained, tracked, and registered in Azure Machine Learning, and served from managed online endpoints. The data layer holds documents in Azure Data Lake Storage Gen2, finance tables in Azure SQL Database, data engineering in Azure Databricks, and Azure AI Search, the retrieval engine we'll use in episodes two and three.",
    "Security runs through every layer: Microsoft Entra ID for sign-in, managed identities so services authenticate without passwords, Azure Key Vault for any remaining secrets, and private endpoints to keep traffic off the public internet.",
    "And observability: Azure Monitor and Application Insights collect logs, metrics, and traces, so we can see latency, failures, cost, and model behaviour in production."]))

LEG = [("User", "user"), ("Application", "app"), ("LLM services", "llm"), ("Agents", "agent"), ("Data", "data"), ("ML", "ml"), ("Security", "security"), ("Monitoring", "monitor")]
add(Scene("mlops", "03 &middot; Architecture", body=f"""
{heading(0, 'MLOps on Azure', 'From data to a monitored model')}
<div style="margin-top:10px">{to_html(MLOPS, scale=.98)}</div>
{rv(2, '<div class="row" style="gap:12px;margin-top:10px">' + ''.join(f'<span class="tag" style="color:{COLORS[k]};border-color:{COLORS[k]}66;background:{COLORS[k]}18">{n}</span>' for n, k in LEG) + '</div>', anim='fadeIn', d=1.5)}""",
    says=[
    "Here is the machine learning lifecycle on Azure. Our synthetic project history lands in Data Lake Storage, and an Azure Machine Learning training job runs our Python script on managed compute.",
    "MLflow, which is built into Azure Machine Learning, tracks every run's parameters and metrics. The best model is registered with a version number, and that version is what we deploy.",
    "The registered model is deployed to a managed online endpoint for real-time predictions, or to a batch endpoint for scheduled scoring. Monitoring watches latency and data drift, and when the data changes, we retrain. This loop is called MLOps. And notice the colour code; we use the same colours in every diagram of the series."]))

add(Scene("sequence", "03 &middot; Architecture", body=f"""
{rv(0, '<div class="kicker">Request flow &middot; &ldquo;Is Project Alpha at risk of going over budget?&rdquo;</div>', anim='fadeIn')}
<div style="margin-top:20px">{seq_html(SEQ)}</div>""", says=[
    "Let's follow one request end to end. A finance manager asks: is Project Alpha at risk of going over budget? The request carries an Entra ID token, and API Management validates it before forwarding it to our FastAPI service.",
    "First, the intent classifier routes the question. It says finance, with ninety-seven percent confidence.",
    "Next, the risk classifier scores Project Alpha's latest spending snapshot. Probability of overrun: ninety-five percent. Risk band: high.",
    "Finally, the service asks an Azure OpenAI model to explain that result in plain business language, and returns the answer with the numbers behind it. The prediction comes from classic machine learning; the explanation comes from generative AI."]))

TREE = """pharma-finance-intelligence-platform/
  pfip/
    data/synthetic.py        # synthetic Contoso Pharma data
    ml/train_overrun.py      # budget-overrun classifier
    ml/train_intent.py       # question-intent classifier
    inference/predictor.py   # load once, predict many
    inference/schemas.py     # validated request/response contracts
    inference/benchmark.py   # online vs batch latency
    api/main.py              # FastAPI inference service
    llm/azure_llm.py         # Azure OpenAI explanation (Entra ID auth)
  tests/                     # 12 tests, no cloud needed
  requirements.txt"""
SETUP = """$ python -m venv .venv && source .venv/bin/activate
$ pip install -r requirements.txt
$ python -m pfip.data.synthetic
$ python -m pfip.ml.train_overrun
$ python -m pfip.ml.train_intent
$ uvicorn pfip.api.main:app --port 8000"""
add(Scene("repo", "04 &middot; Python build", chapter="Python build: project structure", body=f"""
{heading(0, 'Python implementation', 'The repository we grow all series')}
<div class="row" style="gap:30px;margin-top:6px">
 {terminal(TREE, 0, 'tree', font=21, style='flex:1.25', line_delay=.05)}
 {terminal(SETUP, 1, 'setup', font=19, style='flex:1', line_delay=.25)}
</div>""", says=[
    "Time to build. Here is the project structure. The data package generates synthetic data, the ml package trains models, the inference package loads and serves them, the api package exposes FastAPI endpoints, and the llm package talks to Azure OpenAI. Tests live alongside, and this same repository grows through the whole series.",
    "To follow along, create a virtual environment, install the requirements, then run each module in order: generate the data, train both models, and start the API."]))

add(Scene("syn", "04 &middot; Python build", chapter="Synthetic data", body=f"""
{code(SYN, 0, 'pfip/data/synthetic.py', highlights=[(1, line(SYN, 'logit = ('), line(SYN, 'PHASE_RISK.get'), 2), (1, line(SYN, 'probability ='), line(SYN, 'overrun ='), 2)], font=21, gone=2)}
{terminal(OUT['synthetic'], 2, 'python -m pfip.data.synthetic', font=21, style='position:absolute;left:0;right:0;top:0')}""", says=[
    "First, synthetic data. We generate three thousand historical project snapshots with NumPy, using a fixed random seed, so everyone gets identical results.",
    "Here's the important part. The overrun label comes from a hidden rule. Burn rate, change orders, contractor spend share, enrollment delay, and phase risk all push the probability up. We add random noise, so the model can learn the pattern, but never perfectly, just like real data.",
    "Running the module writes three CSV files: sixteen projects, three thousand labelled snapshots with a thirty percent overrun rate, and nine hundred and seventy-five labelled questions for intent routing."]))

add(Scene("train", "04 &middot; Python build", chapter="Training and evaluation", body=f"""
{code(TRAIN, 0, 'pfip/ml/train_overrun.py', highlights=[(0, 2, 5, 1), (1, line(TRAIN, 'candidates = {'), line(TRAIN, 'roc_auc_score(y_val'), 2)], font=21, gone=2)}
{terminal(OUT['train_overrun'], 2, 'python -m pfip.ml.train_overrun', font=21, style='position:absolute;left:0;right:0;top:0')}""", holds={0: .5}, says=[
    "Next, training. We use a scikit-learn pipeline. Categorical columns like phase are one-hot encoded, and numeric columns are standardised. Packing preprocessing and the model together means exactly the same transformation runs at training time and at inference time, which prevents a very common production bug.",
    "We train two candidates, logistic regression and a random forest, and compare them on the validation set using ROC AUC. The class weight setting compensates for having fewer overrun examples than on-budget ones.",
    "Here are the real results. Logistic regression wins on validation, with a ROC AUC of 0.785, so it's selected. On the untouched test set, it scores 0.784, with seventy-four percent recall on overruns. Simple models often win on tabular data with a mostly linear signal, so always compare against a simple baseline."]))

add(Scene("cm", "04 &middot; Python build", body=f"""
<div class="row" style="gap:60px;align-items:center;height:100%">
 {image(0, REPO / 'reports/ep01_confusion_matrix.png', style='width:700px;border-radius:18px;background:#fff;padding:10px')}
 <div style="flex:1">
  {rv(0, '<div class="kicker">Test set &middot; 450 projects</div>', anim='fadeIn')}
  {rv(0, '<div class="bigstat c-green">101 <span style="font-size:36px">of 137</span></div><div class="lead">real overruns caught</div>', d=.5)}
  {rv(1, '<div class="bigstat c-amber" style="margin-top:30px">88</div><div class="lead">false alarms to review</div>')}
  {rv(1, '<div class="lead" style="margin-top:30px">Move the threshold to trade one for the other.</div>', d=.8)}
 </div>
</div>""", says=[
    "And here's the confusion matrix on the test set. The model caught one hundred and one of the one hundred and thirty-seven projects that actually overran.",
    "The cost is eighty-eight false alarms. For a finance team, reviewing a false alarm is cheap, while missing a real overrun is expensive. We can move the decision threshold to trade one for the other."]))

add(Scene("intent", "04 &middot; Python build", chapter="Intent classifier and an honest evaluation", body=f"""
{code(INTENT, 0, 'pfip/ml/train_intent.py', highlights=[(0, 2, 5, 1)], font=22, gone=1)}
{terminal(OUT['train_intent'], 1, 'python -m pfip.ml.train_intent', font=22, style='position:absolute;left:0;right:0;top:0')}
{rv(2, '<div class="card accent"><h3>Lesson: evaluate like the real world</h3><p>Keyword models match words, not meaning. Embeddings (Episode 2) and LLMs capture meaning.</p></div>', anim='fadeUp', style='position:absolute;left:0;right:0;bottom:20px')}""",
    says=[
    "The second model routes questions. TF-IDF turns each question into a vector of word weights, and logistic regression learns which words point to which intent.",
    "Now look carefully at the results. With a random split, accuracy is one hundred percent. That sounds great, but it's misleading, because the test questions share sentence templates with the training questions. When we hold out entire templates, accuracy drops to forty-eight percent.",
    "This is one of the most important lessons in applied AI: always evaluate on data that looks like real usage. Keyword models match words, not meaning. In episode two, embeddings fix this by capturing meaning, and that's why modern routing uses embeddings or a language model."]))

add(Scene("predictor", "04 &middot; Python build", chapter="Inference service", body=f"""
{code(PRED, 0, 'pfip/inference/predictor.py', highlights=[(0, line(PRED, 'joblib.load'), line(PRED, 'joblib.load'), 1), (0, line(PRED, 'def predict_one'), line(PRED, 'risk_band=risk_band'), 1)], font=20, gone=1)}
{code(SCHEMA, 1, 'pfip/inference/schemas.py', highlights=[(1, line(SCHEMA, 'cro_spend_share'), line(SCHEMA, 'cro_spend_share'))], font=20, style='position:absolute;left:0;right:0;top:0')}""",
    says=[
    "Now, inference. The predictor loads the saved model once, at startup, and then serves predictions. It wraps the input in a data frame, calls predict proba, and converts the probability into a risk band that a business user understands.",
    "Pydantic schemas validate every input before the model runs. A contractor spend share of one point seven, for example, is impossible, so the request is rejected with an HTTP four twenty-two error, and the model never sees bad data."]))

add(Scene("api", "04 &middot; Python build", body=f"""
{code(API, 0, 'pfip/api/main.py', highlights=[(0, 1, line(API, 'models.clear()'), 1)], font=21, gone=1)}
{terminal(OUT['curl'], 1, 'uvicorn pfip.api.main:app  +  curl', font=20, style='position:absolute;left:0;right:0;top:0', line_delay=.12)}""",
    says=[
    "The FastAPI service loads both models in its lifespan handler, and exposes a health endpoint, an overrun risk endpoint, and an intent endpoint. Versioned paths, like v1, let us evolve the API without breaking clients.",
    "And here it is running. The health check returns OK. The question about budget variance is routed to finance, with ninety-seven percent confidence. And Project Alpha's snapshot returns a ninety-five percent probability of overrun, risk band high, from model version one point zero point zero."]))

add(Scene("llm", "04 &middot; Python build", chapter="Generative AI with Azure OpenAI", body=f"""
{code(LLM_SHORT, 0, 'pfip/llm/azure_llm.py', highlights=[(0, line(LLM_SHORT, 'base_url='), line(LLM_SHORT, 'base_url='), 1), (1, line(LLM_SHORT, 'token_provider ='), line(LLM_SHORT, 'token_provider ='), 2), (2, line(LLM_SHORT, 'responses.create'), line(LLM_SHORT, 'input=build_prompt'))], font=21)}""",
    says=[
    "Now generative AI on Azure. This module uses the Azure OpenAI v1 API, which works with the standard OpenAI Python client. You simply point the base URL at your resource's openai slash v1 endpoint.",
    "Authentication uses Microsoft Entra ID, through DefaultAzureCredential and a bearer token provider. Locally, that's your az login. In Azure, it's the container's managed identity. No API keys in code or configuration.",
    "We call the Responses API with clear instructions: explain the prediction in two sentences, and never invent numbers. The machine learning model does the math; the language model does the communication."]))

add(Scene("tests", "04 &middot; Python build", body=f"""
{heading(0, 'Quality gate', 'Tests that run without the cloud')}
<div class="row" style="gap:30px;margin-top:10px">
 {terminal('$ pytest\n' + OUT['pytest'], 0, 'pytest', font=26, style='flex:1')}
 <div style="flex:1">{bullets(['Reproducible synthetic data', 'Model behaviour: stressed &gt; healthy risk', 'API validation: bad input &rarr; HTTP 422', 'Azure OpenAI call with a fake client: no network, no cost'], 0, same_step=True, size=27)}</div>
</div>""", says=[
    "Finally, tests. Twelve tests cover reproducible data, model behaviour, API validation, and the Azure OpenAI call, which uses a fake client so the tests run without network access or cost. All twelve pass."]))

add(Scene("enterprise", "05 &middot; Enterprise scenario", chapter="Enterprise scenario: Project Alpha", body=f"""
{heading(0, 'Enterprise scenario', 'Project Alpha &middot; Phase II oncology')}
<div class="grid3" style="margin-top:14px">
 {card(0, 'Nightly batch', 'Score all 16 projects, write risk scores to Azure SQL, refresh finance dashboards.', icon=ic('functions', 60), d=.4)}
 {card(1, 'Ask in plain English', 'Route, score, explain. Alpha: burn rate +35% vs plan, 4 change orders, 10-week enrollment delay &rarr; <b class="c-red">HIGH</b>.', icon=ic('openai', 60))}
 {card(2, 'Human in the loop', 'The model prioritises attention. A finance business partner reviews evidence and decides.', icon=ic('users', 60), accent=True)}
</div>""", says=[
    "Let's bring it back to the business. Every night, a batch job scores all sixteen active projects and writes the risk scores to Azure SQL, where finance dashboards pick them up.",
    "During the day, users ask questions in natural language, and the platform routes them, scores them, and explains them. Project Alpha, our Phase Two oncology programme, shows high risk, driven by a burn rate thirty-five percent above plan, four change orders, and a ten-week enrollment delay.",
    "Importantly, the model doesn't make the decision. It prioritises attention. A finance business partner reviews the explanation, checks the evidence, and decides what to do. Human in the loop is a design requirement, not an afterthought."]))

BENCH = [("p50", 2.47), ("p95", 2.93), ("p99", 3.00)]
bars = ''.join(rv(0, f'<div class="row" style="align-items:center;gap:20px;margin-bottom:18px"><div style="width:80px;font-size:28px;font-weight:800">{n}</div><div class="bar-h" style="width:{v * 200:.0f}px"></div><div style="font-size:28px;font-weight:800">{v:.2f} ms</div></div>', anim='wipeR', d=.4 + .3 * i) for i, (n, v) in enumerate(BENCH))
add(Scene("perf", "06 &middot; Performance &amp; security", chapter="Performance", body=f"""
{heading(0, 'Performance', 'Measured, not guessed')}
<div class="grid2" style="margin-top:10px">
 {rv(0, '<div class="card"><h3>Online inference &middot; 1,000 requests</h3><div style="margin-top:20px">' + bars + '</div></div>', anim='fadeIn')}
 {rv(1, '<div class="card accent"><h3>Batch inference &middot; 1,000 rows</h3><div class="bigstat c-cyan" style="margin-top:18px">3.2 ms</div><div class="lead">total &mdash; about 3 microseconds per row</div></div>', anim='zoomIn')}
</div>
{rv(2, '<div class="card" style="margin-top:28px;border-color:#ffb90088"><h3 class="c-amber">LLM calls: hundreds of ms to seconds, billed per token</h3><p>Use classic ML for volume. Call the LLM where language adds value. Cache, batch, and cap tokens in API Management.</p></div>')}""",
    says=[
    "Performance. Our benchmark measured online inference over one thousand requests: a median of about two and a half milliseconds, and a ninety-ninth percentile of three milliseconds, including input validation.",
    "Batch inference scored one thousand rows in a single call in about three milliseconds, roughly three microseconds per row. That's why batch is the right choice for nightly portfolio scoring.",
    "Compare that with a large language model call, which typically takes hundreds of milliseconds to several seconds, and is billed per token. Rule of thumb: use classic models for high-volume predictions, and call the language model only where language adds value. Cache, batch, and set token limits in API Management."]))

SEC = [("Identity", "Entra ID sign-in, managed identities, least-privilege RBAC", "entra", 0), ("Secrets", "Token auth, no keys in code; Key Vault for the rest", "keyvault", 1),
       ("Network", "Private endpoints for OpenAI, Search, Storage, SQL", "privateendpoint", 1), ("Input &amp; output", "Schema validation; Content Safety and prompt shields", "contentsafety", 2),
       ("Model governance", "Versioned models, registry, approvals", "aml", 2), ("Audit &amp; monitoring", "Who asked what, which model answered, and why", "appinsights", 2)]
add(Scene("security", "06 &middot; Performance &amp; security", chapter="Security", body=f"""
{heading(0, 'Security by design', 'Every layer, from day one')}
<div class="grid3" style="margin-top:14px">{''.join(card(s, t, x, icon=ic(i_, 58), d=.15 * (k % 3)) for k, (t, x, i_, s) in enumerate(SEC))}</div>""",
    says=[
    "Security. Identity first: users sign in with Entra ID, services use managed identities, and role-based access control grants each component only the permissions it needs.",
    "No secrets in code: we use token-based authentication, and Key Vault for anything that must remain a secret. Private endpoints keep Azure OpenAI, AI Search, storage, and SQL off the public internet.",
    "At the application layer, validate every input, filter prompts and responses with Azure AI Content Safety, version every model, and log every prediction, so you can audit who asked what, which model answered, and why."]))

add(Scene("summary", "07 &middot; Summary", chapter="Summary", body=f"""
{heading(0, 'Summary', 'What you learned today')}
{bullets(['<b>Business first:</b> one view across R&amp;D and finance; an orchestrator with specialised agents', '<b>Fundamentals:</b> AI &rarr; ML &rarr; deep learning &rarr; GenAI; classification, splits, metrics, inference', '<b>Azure:</b> Foundry + Azure OpenAI, Azure ML, Container Apps, API Management, Entra ID, Key Vault, Monitor', '<b>Python:</b> two classifiers, FastAPI inference, Azure OpenAI explanation, 12 passing tests'], 0)}""",
    says=[
    "Let's summarise. We started with the business: Contoso Pharma needs one view across research and finance, and we designed a team of specialised agents behind an orchestrator.",
    "We learned the fundamentals: AI, machine learning, deep learning, and generative AI; supervised classification; training, validation, and test splits; metrics; and inference.",
    "We mapped them to Azure: Foundry and Azure OpenAI for language, Azure Machine Learning for the model lifecycle, Container Apps and API Management for serving, and Entra ID, Key Vault, private endpoints, and Azure Monitor for security and operations.",
    "And we built it in Python: two classifiers, a FastAPI inference service, an Azure OpenAI explanation, and twelve passing tests. Every later episode builds on this foundation."]))

IQ = {
    "Beginner": [
        ("What is the difference between AI, ML and deep learning?", "AI is the goal; ML learns rules from data; deep learning uses many-layer neural networks, best for unstructured data.",
         "What is the difference between AI, machine learning, and deep learning? AI is the goal. Machine learning learns rules from data. Deep learning uses many-layer neural networks, and is best for unstructured data."),
        ("Classification vs regression?", "Classification predicts a category; regression predicts a number.",
         "What's the difference between classification and regression? Classification predicts a category. Regression predicts a number."),
        ("What is inference?", "Using a trained model to predict on new, unseen data, online or in batch.",
         "What is inference? Using a trained model to make predictions on new, unseen data, either online or in batch."),
        ("Why split train, validation and test?", "Train to learn, validate to choose and tune, test once for an honest estimate.",
         "Why split data into training, validation, and test sets? Train to learn, validate to choose and tune, and test once for an honest estimate."),
        ("Parameters vs hyperparameters?", "Parameters are learned weights; hyperparameters are settings chosen before training.",
         "Parameters versus hyperparameters? Parameters are learned weights. Hyperparameters are settings we choose before training.")],
    "Intermediate": [
        ("Why can accuracy be misleading?", "With imbalanced classes, predicting the majority looks accurate. Use precision, recall, F1, ROC-AUC.",
         "Why can accuracy be misleading? With imbalanced classes, always predicting the majority class looks accurate. Use precision, recall, F1, and ROC AUC."),
        ("How do you prevent training-serving skew?", "One pipeline for preprocessing + model, versioned, with schema-validated inputs.",
         "How do you prevent training serving skew? Package preprocessing and the model in one versioned pipeline, and validate inputs with a schema."),
        ("Online vs batch inference: when?", "Online for interactive, low-latency requests; batch for scheduled, high-volume, low-cost scoring.",
         "Online versus batch inference: when do you use each? Online for interactive, low-latency requests. Batch for scheduled, high-volume, low-cost scoring."),
        ("Why 100% accuracy, then 48%?", "Template leakage. Group-aware splits give honest estimates; meaning needs embeddings or LLMs.",
         "Why did our intent model score one hundred percent, then forty-eight? Template leakage. Group-aware splits give honest estimates, and capturing meaning needs embeddings or language models."),
        ("How does an app call Azure OpenAI without keys?", "Entra ID tokens via DefaultAzureCredential and managed identity, plus an RBAC role on the resource.",
         "How does an app call Azure OpenAI without API keys? With Entra ID tokens, through DefaultAzureCredential and a managed identity, plus an RBAC role assignment on the resource.")],
    "Advanced": [
        ("Where should classic ML stop and GenAI start?", "Classic ML for structured predictions; LLMs for language, summaries, explanations; orchestrate both.",
         "Where should classic machine learning stop and generative AI start? Classic ML for structured predictions. Language models for understanding, summaries, and explanations. Orchestrate both."),
        ("Design enterprise security for this platform.", "Entra ID, managed identities, least-privilege RBAC, Key Vault, private endpoints, APIM, Content Safety, audit logs.",
         "How would you secure this platform? Entra ID, managed identities, least-privilege RBAC, Key Vault, private endpoints, an API Management gateway, Content Safety, and audit logging."),
        ("Control LLM cost and latency at scale?", "Route simple work to small models or classic ML, cache, cap tokens in APIM, batch, track tokens per request.",
         "How do you control LLM cost and latency at scale? Route simple work to small models or classic ML, cache responses, cap tokens in API Management, batch where possible, and track tokens per request."),
        ("Operationalise the model lifecycle on Azure?", "Azure ML jobs, MLflow tracking, registry versions, managed endpoints with safe rollout, drift monitoring, retraining.",
         "How do you operationalise the model lifecycle on Azure? Azure ML jobs, MLflow tracking, registry versions, managed endpoints with safe rollout, drift monitoring, and retraining."),
        ("Why an orchestrator + specialised agents?", "Separation of concerns, smaller context, scoped tools and permissions, testable and scalable.",
         "Why use an orchestrator with specialised agents instead of one big prompt? Separation of concerns, smaller context, scoped tools and permissions, and agents you can test and scale independently.")]}
for n, (level, qs) in enumerate(IQ.items()):
    add(Scene(f"iq{n}", "08 &middot; Interview prep", chapter="Interview questions" if n == 0 else None, body=f"""
{heading(0, f'Interview questions &middot; {level}', f'{level} level')}
<div style="margin-top:6px">{qa_list([(q, a) for q, a, _ in qs], 1)}</div>""",
        says=[f"{'Now, interview preparation. ' if n == 0 else ''}Here are five {level.lower()} questions."] + [s for _, _, s in qs]))

add(Scene("outro", "Thanks for watching", chapter="Like, subscribe and share", body=f"""
<div class="row" style="height:100%;align-items:center;gap:80px">
 <div style="flex:1">
  {rv(0, '<div class="h1" style="font-size:84px">Thanks for <span class="grad">watching!</span></div>', anim='slideL')}
  <div class="row" style="gap:20px;margin-top:40px">
   {yt_button(0, .6, LIKE, 'Like', '#1f3b73')}
   <div style="position:relative">{yt_button(1, 0, BELL, 'Subscribe', '#e62117')}{rv(1, svg(BELL, 50) + '<span>Subscribed</span>', anim='pop', d=2.4, style='position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:12px;border-radius:999px;background:#3a3f4b;font-size:30px;font-weight:800')}</div>
   {yt_button(2, 0, CHAT, 'Comment', '#0f6b5c')}
   {yt_button(1, 1.2, SHARE, 'Share', '#5b3fa8')}
  </div>
  {rv(2, '<div class="lead" style="margin-top:44px">Source code, Draw.io diagrams and datasets: <b class="c-cyan">link in the description</b></div>', d=.6)}
 </div>
 {portrait(400, 0, .3)}
</div>""", says=[
    "That's it for episode one. If this helped you understand how enterprise AI systems are built, please hit the like button. It really helps the channel reach more engineers.",
    "Subscribe and turn on notifications so you don't miss the rest of the series as we build this platform together. And share it with a colleague who's starting their AI journey.",
    "Tell me in the comments: what business problem would you solve with AI in your organisation? The complete source code, diagrams, and datasets are linked in the description. Thanks for watching, and see you in the next episode."], avatar=False))

THUMBNAIL = f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;width:1280px;height:720px;overflow:hidden;font-family:Inter;color:#fff;background:radial-gradient(900px 600px at 80% 20%,#1659c7 0%,transparent 60%),radial-gradient(700px 500px at 0% 100%,#00838f 0%,transparent 60%),linear-gradient(150deg,#06102a,#0a1c4a)}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(80,160,255,.09) 1px,transparent 1px),linear-gradient(90deg,rgba(80,160,255,.09) 1px,transparent 1px);background-size:64px 64px}}
.ep{{position:absolute;left:56px;top:48px;background:#ffb900;color:#081229;font-weight:900;font-size:30px;padding:8px 20px;border-radius:10px;letter-spacing:.06em}}
.t{{position:absolute;left:56px;top:120px;width:760px;font-weight:900;font-size:86px;line-height:.98;letter-spacing:-.02em;text-shadow:0 6px 30px rgba(0,0,0,.5)}}
.t span{{background:linear-gradient(90deg,#50e6ff,#3aa0ff);-webkit-background-clip:text;color:transparent}}
.s{{position:absolute;left:56px;top:470px;width:740px;font-size:30px;font-weight:700;color:#cfe0ff}}
.icons{{position:absolute;left:56px;bottom:52px;display:flex;gap:18px}}
.icons img{{width:62px;height:62px;background:#fff;border-radius:16px;padding:8px}}
.ph{{position:absolute;right:70px;top:110px;width:400px;height:400px}}
.ph .r{{position:absolute;inset:-14px;border-radius:50%;background:conic-gradient(#50e6ff,#0078d4,#a78bfa,#50e6ff);box-shadow:0 0 90px rgba(80,230,255,.6)}}
.ph img{{position:absolute;inset:0;width:100%;height:100%;border-radius:50%;border:9px solid #081229;background:#fff}}
.brand{{position:absolute;right:60px;bottom:48px;font-weight:800;font-size:24px;color:#9fd8ff;text-align:right}}
</style></head><body><div class="grid"></div><div class="ep">EPISODE 1</div>
<div class="t">AI FUNDAMENTALS <span>&rarr; AZURE AI ARCHITECTURE</span></div>
<div class="s">Classification &middot; Inference &middot; Python &middot; Pharma R&amp;D + Finance use case</div>
<div class="icons">{''.join(f'<img src="{(ICONS / f"{n}.svg").as_uri()}">' for n in ['openai', 'foundry', 'aml', 'aisearch', 'aca', 'keyvault'])}</div>
<div class="ph"><div class="r"></div><img src="{(REPO / 'video/assets/avatar_round.png').as_uri()}"></div>
<div class="brand">ENTERPRISE GENAI &amp;<br>AGENTIC AI ON AZURE</div></body></html>"""

YOUTUBE = {
    "title": "AI Fundamentals to Azure AI Architecture | Classification, Inference & Python | Enterprise GenAI on Azure Ep 1",
    "description": (
        "Start here: the business problem, the AI fundamentals and the Azure architecture behind an enterprise GenAI "
        "platform.\n\nIn Episode 1 of Enterprise GenAI & Agentic AI on Azure we define a realistic (synthetic) pharma "
        "R&D and finance use case, learn AI vs ML vs deep learning vs generative AI, build two classifiers in Python "
        "(budget-overrun risk and question-intent routing), serve them with FastAPI, explain the result with Azure "
        "OpenAI using Microsoft Entra ID (no API keys), and map everything to Microsoft Foundry, Azure Machine "
        "Learning, Azure AI Search, API Management, Container Apps, Key Vault and Azure Monitor.\n\n"
        "What you will learn\n"
        "- How to start an AI project from a business question, and split work across specialised agents\n"
        "- AI, ML, deep learning, GenAI, LLM vs SLM, tokens, context window, embeddings, hallucination\n"
        "- Classification vs regression, train/validation/test, parameters vs hyperparameters, overfitting\n"
        "- Precision, recall, F1, ROC-AUC and the confusion matrix, with real numbers\n"
        "- Training vs inference, online vs batch inference, measured latency\n"
        "- Azure reference architecture, MLOps on Azure Machine Learning, security by design\n"
        "- 15 interview questions from beginner to architect level"),
    "links": ("Source code, datasets and editable Draw.io diagrams: see the repository link for this series.\n"
              "All data is synthetic. Contoso Pharma is a fictional company."),
    "hashtags": ["#AzureAI", "#GenerativeAI", "#MachineLearning", "#AzureOpenAI", "#Python"],
    "tags": ["azure ai", "generative ai", "agentic ai", "azure openai", "microsoft foundry", "azure machine learning",
             "machine learning fundamentals", "classification", "inference", "python machine learning",
             "scikit-learn", "fastapi", "mlops", "ai architecture", "enterprise ai", "llm", "rag", "ai agents",
             "pharma ai", "ai interview questions"],
    "pinned_comment": ("Episode 1 is the foundation for the whole series: every later episode adds to this same "
                       "platform. Which business problem would you solve with AI in your organisation? Tell me below."),
    "promo": ("New series: Enterprise GenAI & Agentic AI on Azure. Episode 1 starts with a real business problem, "
              "then builds the fundamentals, two Python classifiers, a FastAPI inference service and the Azure "
              "architecture around them. Code, datasets and Draw.io diagrams included. Like, subscribe and share "
              "with a colleague starting their AI journey."),
}
