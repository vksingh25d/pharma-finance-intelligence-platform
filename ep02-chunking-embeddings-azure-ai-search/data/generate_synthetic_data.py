"""Generate the synthetic Pharma R&D and Finance corpus used in Episode 2.

All names, numbers and projects are fictional.
"""
from pathlib import Path

from docx import Document as DocxDocument
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table

RAW = Path(__file__).parent / "raw"

ALPHA_REPORT = [
    ("Contoso Pharma - Project Alpha Research Report", None),
    ("1. Executive Summary", "Project Alpha evaluates ALX-101, an oral small-molecule inhibitor of the fibrotic kinase FK-7, "
     "for idiopathic pulmonary fibrosis (IPF). In the 26-week preclinical programme ALX-101 reduced lung collagen deposition "
     "by 38 percent versus vehicle control. The compound was well tolerated at doses up to 30 mg/kg. The team recommends "
     "progressing ALX-101 to a Phase IIa proof-of-concept study."),
    ("2. Background", "Idiopathic pulmonary fibrosis is a progressive lung disease with limited treatment options. "
     "FK-7 signalling drives fibroblast activation and extracellular matrix production. Inhibiting FK-7 is expected to slow "
     "the decline in forced vital capacity (FVC), the primary clinical measure of lung function."),
    ("3. Methods", "The bleomycin-induced mouse model was used with 120 animals randomised into four arms: vehicle, 3 mg/kg, "
     "10 mg/kg and 30 mg/kg ALX-101 dosed once daily. Lung collagen was quantified by hydroxyproline assay. Histology was "
     "scored using the modified Ashcroft scale by two blinded pathologists."),
    ("4. Results", "ALX-101 produced a dose-dependent reduction in hydroxyproline: 12 percent at 3 mg/kg, 27 percent at "
     "10 mg/kg and 38 percent at 30 mg/kg. Mean Ashcroft score fell from 5.1 in the vehicle arm to 3.2 in the 30 mg/kg arm. "
     "Plasma exposure (AUC) increased proportionally with dose. Biomarker MMP-7 fell by 41 percent at the highest dose."),
    ("5. Safety Findings", "No treatment-related mortality was observed. Mild, reversible elevation of liver enzyme ALT was "
     "seen in 4 of 30 animals at 30 mg/kg. No QT prolongation was detected in the cardiac safety panel. The no-observed-"
     "adverse-effect level (NOAEL) was set at 10 mg/kg."),
    ("6. Conclusions and Next Steps", "ALX-101 shows robust anti-fibrotic efficacy with an acceptable safety margin. Next "
     "steps are GLP toxicology, a Phase IIa study CS-ALX-201 in 90 IPF patients, and a liver-safety monitoring plan. "
     "Estimated cost of the next phase is 14.2 million GBP, tracked under cost centre RD-4410."),
]

STUDY_SYNOPSIS = [
    ("Contoso Pharma - Clinical Study Synopsis CS-ALX-201", None),
    ("Study Design", "CS-ALX-201 is a randomised, double-blind, placebo-controlled Phase IIa study of ALX-101 in adults "
     "with idiopathic pulmonary fibrosis. Ninety patients will be randomised 2:1 to ALX-101 20 mg or placebo for 24 weeks."),
    ("Primary Endpoint", "The primary endpoint is the change from baseline in forced vital capacity (FVC) in millilitres at week 24."),
    ("Secondary Endpoints", "Secondary endpoints include time to first acute exacerbation, change in six-minute walk distance, "
     "patient-reported cough severity and serum MMP-7 levels."),
    ("Key Inclusion Criteria", "Adults aged 40 to 80 years with a confirmed IPF diagnosis within five years, FVC of at least "
     "45 percent predicted, and stable background therapy for at least eight weeks."),
    ("Safety Monitoring", "Liver function tests are performed every two weeks for the first 12 weeks because of the ALT "
     "signal seen preclinically. An independent data monitoring committee reviews unblinded safety data quarterly."),
    ("Sites and Timeline", "The study runs at 18 sites in the UK, Germany and Spain. First patient in is planned for Q2 2027 "
     "and the last patient last visit for Q3 2028."),
]

LAB_REPORT_MD = """# Contoso Pharma Laboratory Report LR-2026-118: ALX-101 Stability and Potency

## Summary
Accelerated stability testing of ALX-101 tablets (20 mg) shows the product remains within specification for 6 months at 40C/75% RH.

## Potency Results
| Batch | Month 0 assay (%) | Month 3 assay (%) | Month 6 assay (%) | Impurity B (%) |
|-------|-------------------|-------------------|-------------------|----------------|
| B-101 | 100.2 | 99.6 | 98.9 | 0.12 |
| B-102 | 99.8 | 99.1 | 98.4 | 0.15 |
| B-103 | 100.5 | 99.9 | 99.2 | 0.10 |

## Interpretation
All batches meet the acceptance criterion of 95.0 to 105.0 percent assay. Impurity B stays below the 0.20 percent limit.
Batch B-102 shows the steepest decline and is flagged for trend monitoring.

## Method
Assay by HPLC-UV at 254 nm using reference standard RS-ALX-01. Dissolution by USP apparatus II at 50 rpm.
"""

FIN_POLICY_MD = """# Contoso Pharma Finance Policy FP-07: R&D Spend Approval and Budget Control

## Purpose
This policy defines approval limits and variance controls for research and development spend.

## Approval Limits
- Purchase orders up to 25,000 GBP require approval by the project lead.
- Purchase orders between 25,000 and 250,000 GBP require approval by the R&D finance business partner.
- Purchase orders above 250,000 GBP require approval by the R&D Finance Director and the VP of the therapy area.

## Budget Variance Rules
A project whose actual spend exceeds the approved budget by more than 10 percent in a quarter must submit a variance
explanation within 15 working days. Variances above 20 percent trigger a formal re-forecast and steering committee review.

## Vendor Invoices
Invoices must reference a valid purchase order and cost centre. Invoices without a purchase order are placed on hold.
Contract research organisation (CRO) invoices are matched against milestone schedules before payment.
"""

REG_GUIDE_TXT = """Contoso Pharma Regulatory Guideline Summary RG-12: Data Integrity for Clinical and Laboratory Records

Principle. All clinical and laboratory records must be attributable, legible, contemporaneous, original and accurate (ALCOA+).

Electronic Records. Systems that hold GxP data must keep audit trails that record who changed a record, when, and why.
Audit trails must be reviewed periodically and cannot be disabled by end users.

AI-Assisted Summaries. Summaries generated with AI tools are decision-support only. A qualified person must review the
summary against the source record before it is used in a regulatory submission.

Retention. Clinical trial master file documents are retained for at least 25 years after study completion.
"""

BUDGET_ROWS = [
    ("Project Alpha", "RD-4410", "Respiratory", 9_500_000, 10_830_000, "CRO Fibrotech Labs", "Q4 2026"),
    ("Project Bravo", "RD-4520", "Oncology", 12_000_000, 11_400_000, "BioAssay Partners", "Q4 2026"),
    ("Project Charlie", "RD-4630", "Immunology", 6_200_000, 7_750_000, "ImmunoCRO Ltd", "Q4 2026"),
    ("Project Delta", "RD-4740", "Vaccines", 15_000_000, 14_100_000, "VaxScale Manufacturing", "Q4 2026"),
    ("Project Echo", "RD-4850", "Neuroscience", 4_800_000, 4_950_000, "NeuroImaging Co", "Q4 2026"),
    ("Project Foxtrot", "RD-4960", "Rare Diseases", 3_100_000, 3_820_000, "GenomeSeq Analytics", "Q4 2026"),
]

INVOICE_ROWS = [
    ("INV-90311", "PO-55120", "CRO Fibrotech Labs", "RD-4410", 420_000, "Milestone 3: 26-week tox report", "Paid"),
    ("INV-90342", "PO-55120", "CRO Fibrotech Labs", "RD-4410", 615_000, "Milestone 4: GLP tox start", "On hold"),
    ("INV-90388", "PO-55201", "ImmunoCRO Ltd", "RD-4630", 1_150_000, "Assay development overrun", "Paid"),
    ("INV-90401", None, "LabSupplies Direct", "RD-4520", 18_400, "Consumables (no PO)", "On hold"),
    ("INV-90415", "PO-55302", "VaxScale Manufacturing", "RD-4740", 2_300_000, "Fill-finish batch 2", "Paid"),
]


def write_pdf(path: Path, sections) -> None:
    styles = getSampleStyleSheet()
    story = []
    for heading, body in sections:
        story.append(Paragraph(heading, styles["Title" if body is None else "Heading2"]))
        if body:
            story.append(Paragraph(body, styles["BodyText"]))
        story.append(Spacer(1, 10))
    SimpleDocTemplate(str(path), pagesize=A4, title=sections[0][0]).build(story)


def write_docx(path: Path, sections) -> None:
    doc = DocxDocument()
    for heading, body in sections:
        doc.add_heading(heading, level=0 if body is None else 1)
        if body:
            doc.add_paragraph(body)
    doc.save(path)


def write_xlsx(path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "BudgetVsActual"
    ws.append(["Project", "CostCentre", "TherapyArea", "BudgetGBP", "ActualGBP", "MainVendor", "Period"])
    for row in BUDGET_ROWS:
        ws.append(list(row))
    inv = wb.create_sheet("VendorInvoices")
    inv.append(["InvoiceId", "PurchaseOrder", "Vendor", "CostCentre", "AmountGBP", "Description", "Status"])
    for row in INVOICE_ROWS:
        inv.append(list(row))
    wb.save(path)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    write_pdf(RAW / "project_alpha_research_report.pdf", ALPHA_REPORT)
    write_docx(RAW / "clinical_study_synopsis_cs_alx_201.docx", STUDY_SYNOPSIS)
    (RAW / "lab_report_lr_2026_118.md").write_text(LAB_REPORT_MD, encoding="utf-8")
    (RAW / "finance_policy_fp_07.md").write_text(FIN_POLICY_MD, encoding="utf-8")
    (RAW / "regulatory_guideline_rg_12.txt").write_text(REG_GUIDE_TXT, encoding="utf-8")
    write_xlsx(RAW / "rd_budget_fy2026.xlsx")
    for f in sorted(RAW.iterdir()):
        print(f"generated {f.name:45s} {f.stat().st_size:>7,d} bytes")


if __name__ == "__main__":
    main()
