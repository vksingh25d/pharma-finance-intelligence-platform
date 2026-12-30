"""Synthetic Contoso Pharma R&D and Finance corpus (fictional company, no real data)."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    domain: str  # "rnd" | "clinical" | "finance" | "policy"
    text: str
    metadata: dict = field(default_factory=dict)


DOCUMENTS = [
    Document("RND-001", "Project Alpha interim research report", "rnd",
             "Project Alpha investigates compound PX-101, a selective kinase inhibitor for rheumatoid arthritis. "
             "In pre-clinical models PX-101 reduced joint inflammation by 42 percent versus placebo. "
             "The research team at the Cambridge lab recommends moving PX-101 into a Phase II dose-ranging study.",
             {"project": "Project Alpha", "year": 2026}),
    Document("RND-002", "Project Alpha toxicology summary", "rnd",
             "Toxicology studies for PX-101 in Project Alpha showed no serious adverse events at therapeutic doses. "
             "Mild liver enzyme elevation was observed at the highest dose, so liver monitoring is required in Phase II.",
             {"project": "Project Alpha", "year": 2026}),
    Document("RND-003", "Project Bravo oncology research update", "rnd",
             "Project Bravo studies antibody BX-220 for non-small cell lung cancer. "
             "BX-220 shrank tumours in 31 percent of mouse xenograft models. "
             "Manufacturing scale-up of BX-220 is the main technical risk for Project Bravo.",
             {"project": "Project Bravo", "year": 2026}),
    Document("CLN-001", "Phase II trial protocol PX-101", "clinical",
             "Trial CT-2041 is a Phase II randomised study of PX-101 in 240 rheumatoid arthritis patients across 18 sites. "
             "The primary endpoint is ACR20 response at week 12. Vendor MedTrial CRO manages site monitoring.",
             {"project": "Project Alpha", "trial": "CT-2041"}),
    Document("CLN-002", "Project Bravo first-in-human plan", "clinical",
             "Trial CT-3310 is a Phase I first-in-human study of BX-220 in 36 patients. "
             "Enrollment is delayed by eight weeks because of a manufacturing batch release issue.",
             {"project": "Project Bravo", "trial": "CT-3310"}),
    Document("FIN-001", "Project Alpha FY2026 budget", "finance",
             "Project Alpha has an approved FY2026 budget of 12.0 million USD under cost centre CC-410. "
             "Actual spend to date is 13.1 million USD, a budget variance of 1.1 million USD over budget. "
             "The main cost drivers are MedTrial CRO site monitoring fees and additional toxicology studies.",
             {"project": "Project Alpha", "cost_centre": "CC-410"}),
    Document("FIN-002", "Project Bravo FY2026 budget", "finance",
             "Project Bravo has an approved FY2026 budget of 18.5 million USD under cost centre CC-520. "
             "Actual spend to date is 15.2 million USD, which is 3.3 million USD under budget because enrollment was delayed.",
             {"project": "Project Bravo", "cost_centre": "CC-520"}),
    Document("FIN-003", "Vendor invoices Q3", "finance",
             "In Q3 MedTrial CRO invoiced 2.4 million USD to cost centre CC-410 for Trial CT-2041 site monitoring. "
             "BioScale Manufacturing invoiced 1.7 million USD to cost centre CC-520 for BX-220 batch production.",
             {"quarter": "Q3"}),
    Document("RND-004", "Project Charlie dermatology research", "rnd",
             "Project Charlie evaluates topical cream CX-330 for psoriasis. Early research findings show a 25 percent "
             "reduction in plaque area. The study team flagged formulation stability as a research risk.",
             {"project": "Project Charlie", "year": 2026}),
    Document("RND-005", "Project Echo vaccine research", "rnd",
             "Project Echo develops mRNA vaccine EX-510 for respiratory syncytial virus. Animal studies produced strong "
             "neutralising antibody responses. Cold-chain logistics is the main operational risk.",
             {"project": "Project Echo", "year": 2026}),
    Document("FIN-004", "Project Charlie FY2026 budget", "finance",
             "Project Charlie has an approved FY2026 budget of 7.5 million USD under cost centre CC-610. Actual spend is "
             "7.9 million USD, a variance of 0.4 million USD over budget driven by stability testing.",
             {"project": "Project Charlie", "cost_centre": "CC-610"}),
    Document("FIN-005", "Project Echo FY2026 budget", "finance",
             "Project Echo has an approved FY2026 budget of 5.2 million USD under cost centre CC-710. Actual spend is "
             "6.1 million USD, a variance of 0.9 million USD over budget caused by cold-chain storage contracts.",
             {"project": "Project Echo", "cost_centre": "CC-710"}),
    Document("FIN-006", "Department R&D expenditure summary", "finance",
             "Immunology department spend is 20.6 million USD across Projects Alpha and Charlie. Oncology department "
             "spend is 15.2 million USD for Project Bravo. Vaccines department spend is 6.1 million USD for Project Echo.",
             {"quarter": "YTD"}),
    Document("POL-001", "Financial policy on budget overruns", "policy",
             "Any R&D project exceeding its approved budget by more than 5 percent must submit a variance justification "
             "to the Finance Business Partner and obtain approval from the R&D Investment Committee.",
             {"policy": "FP-07"}),
    Document("POL-002", "Clinical data privacy guideline", "policy",
             "Patient-level clinical data must be pseudonymised before use in analytics or AI systems. "
             "Only aggregated trial results may be shared with finance teams.",
             {"policy": "CP-02"}),
]

# Golden evaluation dataset: question, relevant document ids, reference answer.
GOLDEN_SET = [
    {"question": "Summarize the research findings of Project Alpha.",
     "relevant": ["RND-001", "RND-002"],
     "reference": "PX-101 reduced joint inflammation by 42 percent with no serious adverse events; liver monitoring is required."},
    {"question": "What is the budget variance for Project Alpha?",
     "relevant": ["FIN-001"],
     "reference": "Project Alpha is 1.1 million USD over its 12.0 million USD budget."},
    {"question": "What are the major cost drivers of Project Alpha?",
     "relevant": ["FIN-001", "FIN-003"],
     "reference": "MedTrial CRO site monitoring fees and additional toxicology studies."},
    {"question": "Which vendor manages site monitoring for the PX-101 trial and how much did it invoice?",
     "relevant": ["CLN-001", "FIN-003"],
     "reference": "MedTrial CRO manages monitoring for CT-2041 and invoiced 2.4 million USD in Q3."},
    {"question": "Why is Project Bravo under budget?",
     "relevant": ["FIN-002", "CLN-002"],
     "reference": "Project Bravo is 3.3 million USD under budget because enrollment was delayed by a manufacturing batch issue."},
    {"question": "What approval is needed when a project exceeds its budget?",
     "relevant": ["POL-001"],
     "reference": "Overruns above 5 percent need a variance justification and R&D Investment Committee approval."},
    {"question": "Does Project Alpha need a variance justification under the overrun policy?",
     "relevant": ["FIN-001", "POL-001"],
     "reference": "Yes, a 1.1 million USD overrun on 12.0 million USD is about 9 percent, above the 5 percent threshold."},
    {"question": "What is the main technical risk for the lung cancer antibody?",
     "relevant": ["RND-003"],
     "reference": "Manufacturing scale-up of BX-220."},
    {"question": "Which outsourced partner bills cost centre CC-410 and for which study?",
     "relevant": ["FIN-003", "CLN-001"],
     "reference": "MedTrial CRO bills CC-410 for site monitoring of Trial CT-2041."},
    {"question": "How much is the immunology department spending on R&D?",
     "relevant": ["FIN-006"],
     "reference": "Immunology spend is 20.6 million USD across Projects Alpha and Charlie."},
    {"question": "Why is enrollment late for the BX-220 first-in-human study and what did it do to the budget?",
     "relevant": ["CLN-002", "FIN-002"],
     "reference": "A manufacturing batch release issue delayed enrollment by eight weeks, leaving Project Bravo 3.3 million USD under budget."},
]

# Structured finance table (stands in for Azure SQL Database in the agentic tools).
BUDGETS = {
    "Project Alpha": {"cost_centre": "CC-410", "budget_musd": 12.0, "actual_musd": 13.1},
    "Project Bravo": {"cost_centre": "CC-520", "budget_musd": 18.5, "actual_musd": 15.2},
    "Project Charlie": {"cost_centre": "CC-610", "budget_musd": 7.5, "actual_musd": 7.9},
    "Project Delta": {"cost_centre": "CC-620", "budget_musd": 9.0, "actual_musd": 8.4},
    "Project Echo": {"cost_centre": "CC-710", "budget_musd": 5.2, "actual_musd": 6.1},
    "Project Foxtrot": {"cost_centre": "CC-720", "budget_musd": 4.0, "actual_musd": 3.6},
}
