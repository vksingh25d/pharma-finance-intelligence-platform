"""Synthetic datasets for the Contoso Pharma R&D and Finance Intelligence Platform.

Everything here is randomly generated. No real company, project, patient or financial data is used.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from pfip.config import DATA_DIR, RANDOM_SEED

PROJECT_NAMES = [
    "Alpha", "Beta", "Gamma", "Delta", "Epsilon", "Zeta", "Eta", "Theta",
    "Iota", "Kappa", "Lambda", "Omicron", "Sigma", "Tau", "Phi", "Omega",
]
THERAPEUTIC_AREAS = ["Oncology", "Immunology", "Neuroscience", "Vaccines", "Respiratory"]
PHASES = ["Discovery", "Preclinical", "Phase I", "Phase II", "Phase III"]
DEPARTMENTS = ["Discovery Biology", "Clinical Operations", "Translational Medicine", "Regulatory Affairs"]
PHASE_BUDGET_MUSD = {
    "Discovery": (2, 8), "Preclinical": (5, 15), "Phase I": (10, 30),
    "Phase II": (25, 80), "Phase III": (80, 250),
}
PHASE_RISK = {"Discovery": -0.6, "Preclinical": -0.3, "Phase I": 0.0, "Phase II": 0.35, "Phase III": 0.6}


def generate_projects(seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Return the current R&D project portfolio (one row per project)."""
    rng = np.random.default_rng(seed)
    rows = []
    for i, name in enumerate(PROJECT_NAMES):
        phase = "Phase II" if name == "Alpha" else str(rng.choice(PHASES))
        low, high = PHASE_BUDGET_MUSD[phase]
        rows.append({
            "project_id": f"PRJ-{1001 + i}",
            "project_name": f"Project {name}",
            "therapeutic_area": "Oncology" if name == "Alpha" else str(rng.choice(THERAPEUTIC_AREAS)),
            "phase": phase,
            "department": str(rng.choice(DEPARTMENTS)),
            "cost_centre": f"CC-{rng.integers(4100, 4999)}",
            "annual_budget_musd": round(float(rng.uniform(low, high)), 1),
        })
    return pd.DataFrame(rows)


def generate_overrun_history(n_rows: int = 3000, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Return labelled historical project snapshots for budget-overrun classification.

    Each row is a project at a point in time. The label ``overrun`` is 1 when the project
    finished more than 10% over budget. The label is produced by a known (hidden) rule plus
    noise, so a model can learn it but never perfectly.
    """
    rng = np.random.default_rng(seed)
    phase = rng.choice(PHASES, size=n_rows, p=[0.15, 0.2, 0.25, 0.25, 0.15])
    area = rng.choice(THERAPEUTIC_AREAS, size=n_rows)
    budget = np.array([rng.uniform(*PHASE_BUDGET_MUSD[p]) for p in phase])
    months_elapsed_pct = rng.uniform(0.1, 0.9, size=n_rows)
    burn_rate_ratio = rng.lognormal(mean=0.0, sigma=0.22, size=n_rows)
    spend_to_date_pct = np.clip(months_elapsed_pct * burn_rate_ratio, 0.01, 1.6)
    change_orders = rng.poisson(lam=1.5, size=n_rows)
    cro_spend_share = rng.uniform(0.1, 0.8, size=n_rows)
    is_clinical = np.isin(phase, ["Phase I", "Phase II", "Phase III"])
    enrollment_delay_weeks = np.where(is_clinical, rng.gamma(shape=1.5, scale=4.0, size=n_rows), 0.0)

    logit = (
        -2.0
        + 4.0 * (burn_rate_ratio - 1.0)
        + 0.35 * change_orders
        + 1.5 * (cro_spend_share - 0.45)
        + 0.06 * enrollment_delay_weeks
        + np.vectorize(PHASE_RISK.get)(phase)
        + rng.normal(0.0, 0.6, size=n_rows)
    )
    probability = 1.0 / (1.0 + np.exp(-logit))
    overrun = (rng.uniform(size=n_rows) < probability).astype(int)

    return pd.DataFrame({
        "phase": phase,
        "therapeutic_area": area,
        "budget_musd": budget.round(1),
        "months_elapsed_pct": months_elapsed_pct.round(3),
        "spend_to_date_pct": spend_to_date_pct.round(3),
        "burn_rate_ratio": burn_rate_ratio.round(3),
        "change_orders": change_orders,
        "cro_spend_share": cro_spend_share.round(3),
        "enrollment_delay_weeks": enrollment_delay_weeks.round(1),
        "overrun": overrun,
    })


INTENT_TEMPLATES: dict[str, list[str]] = {
    "rd_research": [
        "Summarize the research findings of {project}",
        "Find research documents related to {topic}",
        "Compare findings across {topic} research papers",
        "What were the key results of the {topic} assay in {project}?",
        "Which laboratory reports mention {topic}?",
        "Retrieve evidence supporting the research summary for {project}",
        "What is the scientific hypothesis behind {project}?",
        "List drug development reports for {project}",
    ],
    "clinical": [
        "What is the enrollment status of the {phase} trial for {project}?",
        "List adverse events reported in the {project} clinical study",
        "Which trial sites are recruiting patients for {project}?",
        "What is the primary endpoint of the {area} study?",
        "How many patients completed the {project} trial?",
        "Show the clinical trial metadata for {project}",
        "When is the next interim analysis for the {phase} study?",
        "Which inclusion criteria are used in the {area} trial?",
    ],
    "finance": [
        "What is the current budget for {project}?",
        "What is the budget variance for {project}?",
        "Identify projects exceeding their allocated budgets",
        "Explain the major cost drivers in {department}",
        "Compare R&D expenditure across departments",
        "Show vendor invoices for {project} in {month}",
        "What is the forecast spend for {project} this quarter?",
        "Show purchase orders raised by {department}",
        "Identify anomalies in project expenditure for {project}",
    ],
    "compliance": [
        "Which regulatory guidelines apply to {area} trials?",
        "Does {project} follow good clinical practice for {topic}?",
        "Is the vendor contract for {project} compliant with the financial policy?",
        "What approvals are required before sharing {project} data externally?",
        "Check data privacy requirements for {project} trial data",
        "Which audit findings are open for {department}?",
        "What does the policy say about consultant expenses in {department}?",
    ],
    "reporting": [
        "Generate a monthly financial report for {month}",
        "Create an executive summary for {project}",
        "Prepare a quarterly R&D portfolio report",
        "Build a budget versus actual summary for {department}",
        "Combine R&D and finance information to produce project intelligence for {project}",
        "Draft a one-page status report for {project}",
        "Produce a slide-ready overview of the {area} portfolio",
    ],
}
TOPICS = ["kinase inhibitors", "monoclonal antibodies", "mRNA vaccines", "biomarkers",
          "toxicology", "pharmacokinetics", "cell therapy", "protein degradation"]
MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
PREFIXES = ["", "", "", "Please ", "Can you ", "Quick question: ", "I need to know: "]


def generate_intent_questions(n_per_template: int = 25, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Return labelled natural-language questions used to route user requests."""
    rng = np.random.default_rng(seed)
    rows = []
    for intent, templates in INTENT_TEMPLATES.items():
        for template_id, template in enumerate(templates):
            for _ in range(n_per_template):
                text = template.format(
                    project=f"Project {rng.choice(PROJECT_NAMES)}",
                    topic=rng.choice(TOPICS),
                    phase=rng.choice(PHASES[2:]),
                    area=rng.choice(THERAPEUTIC_AREAS),
                    department=rng.choice(DEPARTMENTS),
                    month=rng.choice(MONTHS),
                )
                text = rng.choice(PREFIXES) + text
                rows.append({"question": text, "intent": intent, "template_id": f"{intent}-{template_id}"})
    return pd.DataFrame(rows).sample(frac=1.0, random_state=seed).reset_index(drop=True)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    datasets = {
        "projects.csv": generate_projects(),
        "overrun_history.csv": generate_overrun_history(),
        "intent_questions.csv": generate_intent_questions(),
    }
    for file_name, frame in datasets.items():
        frame.to_csv(DATA_DIR / file_name, index=False)
        print(f"wrote {file_name:<22} rows={len(frame):>5}  columns={frame.shape[1]}")

    history = datasets["overrun_history.csv"]
    print(f"\noverrun rate in history: {history['overrun'].mean():.1%}")
    print(datasets["projects.csv"].head(5).to_string(index=False))


if __name__ == "__main__":
    main()
