"""Synthetic Contoso Pharma data shared by every episode (no real business data)."""

PROJECTS = {
    "Alpha": {"therapy_area": "Oncology", "phase": "Phase II", "cost_center": "CC-RD-101"},
    "Bravo": {"therapy_area": "Immunology", "phase": "Phase I", "cost_center": "CC-RD-102"},
    "Charlie": {"therapy_area": "Respiratory", "phase": "Phase III", "cost_center": "CC-RD-103"},
    "Delta": {"therapy_area": "Vaccines", "phase": "Pre-clinical", "cost_center": "CC-RD-104"},
    "Echo": {"therapy_area": "Neuroscience", "phase": "Phase II", "cost_center": "CC-RD-105"},
    "Foxtrot": {"therapy_area": "Rare Disease", "phase": "Phase I", "cost_center": "CC-RD-106"},
}

RESEARCH_DOCS = [
    {"id": "RD-001", "project": "Alpha", "title": "Alpha Phase II interim efficacy report",
     "text": "Alpha showed a 31% objective response rate at week 24; enrolment is 18% behind plan due to site activation delays."},
    {"id": "RD-002", "project": "Alpha", "title": "Alpha CRO amendment memo",
     "text": "Two additional CRO sites were contracted in Q3 to recover Alpha enrolment, adding imaging and monitoring scope."},
    {"id": "RD-003", "project": "Charlie", "title": "Charlie Phase III protocol summary",
     "text": "Charlie Phase III randomises 1,200 patients across 140 sites with a primary endpoint of FEV1 change at week 52."},
    {"id": "RD-004", "project": "Echo", "title": "Echo biomarker study",
     "text": "Echo biomarker panel reduced screen failures by 22% and lowered per-patient screening cost."},
    {"id": "RD-005", "project": "Delta", "title": "Delta pre-clinical toxicology",
     "text": "Delta toxicology package completed with no dose-limiting findings; IND filing planned for Q2."},
]

# Budget vs actual for the current fiscal year, in USD thousands.
BUDGETS = {
    "Alpha": {"budget": 4200, "actual": 5150},
    "Bravo": {"budget": 1800, "actual": 1690},
    "Charlie": {"budget": 9600, "actual": 9880},
    "Delta": {"budget": 1100, "actual": 980},
    "Echo": {"budget": 2700, "actual": 2450},
    "Foxtrot": {"budget": 900, "actual": 1240},
}

TRANSACTIONS = [
    {"id": "TX-9001", "project": "Alpha", "category": "CRO services", "amount": 610, "month": "2026-09"},
    {"id": "TX-9002", "project": "Alpha", "category": "Imaging", "amount": 240, "month": "2026-10"},
    {"id": "TX-9003", "project": "Alpha", "category": "Site monitoring", "amount": 180, "month": "2026-10"},
    {"id": "TX-9004", "project": "Foxtrot", "category": "Lab consumables", "amount": 95, "month": "2026-09"},
    {"id": "TX-9005", "project": "Foxtrot", "category": "Consultancy", "amount": 310, "month": "2026-11"},
    {"id": "TX-9006", "project": "Charlie", "category": "CRO services", "amount": 420, "month": "2026-10"},
    {"id": "TX-9007", "project": "Echo", "category": "Biomarker assays", "amount": 75, "month": "2026-10"},
]

POLICIES = {
    "variance_threshold_pct": 10,
    "approval_required_above_k": 250,
    "text": "Variance above 10% of budget must be explained; single spend above $250k needs finance approval.",
}
