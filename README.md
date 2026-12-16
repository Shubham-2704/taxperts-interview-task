# Taxperts – Applied AI Engineer Assessment (Question Set 1)

**Role:** Applied AI Engineer – Agentic Workflows & Multimodal Media
**Company:** Saurabh Softsourcing Pvt. Ltd. / Taxperts

This repository contains my submission for all three questions.

| # | Question | Folder | Status |
|---|---|---|---|
| Q1 | Prompt Engineering – Australian Property Video | [01_Property_Video](https://github.com/Shubham-2704/taxperts-interview-task/tree/main/01_Property_Video) | Complete |
| Q2 | Accounting & Bookkeeping Data Cleaning | [02_Cleaned_Invoices](https://github.com/Shubham-2704/taxperts-interview-task/tree/main/02_Cleaned_Invoices) | Complete |
| Q3 | AI Accuracy, Client Correspondence & Human-in-the-Loop Workflow | [03_AI_Workflow_Report](https://github.com/Shubham-2704/taxperts-interview-task/tree/main/03_AI_Workflow_Report) | Complete |

---

## Q1 – Australian Property Video

**What was asked:** turn the supplied property presentation into a 30–45 second MP4 promo with an AI presenter or narrated voice, smooth motion, image animation, at least one 360° / rotating-image effect, only facts from the presentation, and a clear call to action.

**Files**
| Deliverable | Link |
|---|---|
| Final video (42.5 s, 1080p, AI voiceover) | [48 Wattle Grove Promo v3 Deck Scroll.mp4](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/01_Property_Video/48%20Wattle%20Grove%20Promo%20v3%20Deck%20Scroll.mp4) |
| Alternate version (44 s) | [48 Wattle Grove Promo v2.mp4](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/01_Property_Video/48%20Wattle%20Grove%20Promo%20v2.mp4) |
| Prompt, voiceover script and notes | [Q1_Prompts.docx](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/01_Property_Video/Q1_Prompts.docx) |
| Thumbnail (1280×720) | [Thumbnail.jpg](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/01_Property_Video/Thumbnail.jpg) |
| Source presentation | [Australian_Property_Source_Presentation (1).pptx](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/01_Property_Video/Australian_Property_Source_Presentation%20%281%29.pptx) |

**Summary**
- Property: 48 Wattle Grove, Oakleigh South VIC 3167, a development site (approx. 811 m², up to 3 townhouses, subject to council approval).
- AI voice: ElevenLabs, realistic 25–30-year-old female voice, warm Australian tone.
- Video walks through the slides: property highlights → local sales evidence → proposed scheme → Harbourview Property, ending with a call to action (harbourviewproperty.com.au).
- Only facts from the presentation are used; "STCA" and "dimensions approximate" are shown on screen.

---

## Q2 – Accounting & Bookkeeping Data Cleaning

**What was asked:** clean and standardise a client invoice register with an automated method (no manual edits), remove exact duplicates, flag negative or missing amounts, and calculate (a) total valid unique invoices, (b) valid pre-tax total and (c) total valid outstanding, with verification. Missing monetary values must not be guessed.

**Data used:** the dataset linked in the assessment email:
[sample_invoices.csv](https://github.com/RichieGarafola/invoice-reconciliation-tool/blob/main/data/sample_invoices.csv) (35 invoices) and
[sample_payments.csv](https://github.com/RichieGarafola/invoice-reconciliation-tool/blob/main/data/sample_payments.csv) (33 payments). The invoice file has no payment-status column, so status and outstanding balance were calculated by reconciling payments against invoices.

**Files**
| # | Required | File |
|---|---|---|
| 1 | Cleaned CSV file | [Cleaned_Invoices.csv](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/02_Cleaned_Invoices/Cleaned_Invoices.csv) |
| 2 | Script used to clean the data | [clean_invoices.py](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/02_Cleaned_Invoices/clean_invoices.py) |
| 3 | Change log | [Change_Log.txt](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/02_Cleaned_Invoices/Change_Log.txt) |
| 4 | Summary figures + verification notes | [Summary.txt](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/02_Cleaned_Invoices/Summary.txt) |
| – | Raw input data | [raw_sample_invoices.csv](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/02_Cleaned_Invoices/raw_sample_invoices.csv), [raw_sample_payments.csv](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/02_Cleaned_Invoices/raw_sample_payments.csv) |

**Results**
| Metric | Value |
|---|---|
| (a) Valid unique invoices | **35** |
| (b) Valid pre-tax total | **4,221,510.43** |
| (c) Total valid outstanding | **1,172,073.73** |
| Total received | 3,049,853.47 |
| Paid / Partially paid / Unpaid / Overpaid | 22 / 2 / 10 / 1 |
| Overpaid (credit owed to client) | 416.77 (INV-2025-0027) |
| Late payments flagged | 8 |

**Verification**
- The invoice total was re-calculated separately with Python's plain `csv` module and matches the pandas total.
- Invoiced minus received (1,171,656.96) equals outstanding (1,172,073.73) minus overpaid (416.77).
- Row reconciliation: 35 raw = 35 kept + 0 duplicates removed.
- No monetary value was guessed or filled in. Problems are flagged only.

**Notes**
- The dataset has no GST column, so amounts are treated as pre-tax.
- The dataset has no currency column, so amounts are shown without one.

**How to run**
```bash
pip install -r requirements.txt
python 02_Cleaned_Invoices/clean_invoices.py
```

---

## Q3 – AI Accuracy, Client Correspondence & Human-in-the-Loop Workflow

**What was asked:** create an AI prompt or script that reviews invoice rows and returns structured error flags with reasons, test it on five rows and report accuracy, draft a client follow-up email for one flagged row (for human review before sending), and describe an end-to-end workflow with human approval, including time saved per 50 records.

**Report:** [03_AI_Workflow_Report.docx](https://github.com/Shubham-2704/taxperts-interview-task/blob/main/03_AI_Workflow_Report/03_AI_Workflow_Report.docx)

| # | Required | Where in the report |
|---|---|---|
| 1 | Error-detection prompt | Section 1: prompt with 10 checks, severity levels and a JSON output schema |
| 2 | 5-row test results table | Section 2: 5 real rows (clean, overpaid, unpaid, partially paid, late payment). **Accuracy: 5 / 5** |
| 3 | Sample follow-up email draft | Section 3: email for INV-2025-0027 (overpaid by 416.77), marked *DRAFT – Pending human review* |
| 4 | Workflow & time-savings breakdown | Section 4: 8-step workflow, what stays under human review, and an estimate of **180 → 48 min per 50 records (~73% saved)** with assumptions stated |

---

## Repository structure
```
taxperts-interview-task/
├── README.md
├── requirements.txt
├── 01_Property_Video/          (Q1)
│   ├── 48 Wattle Grove Promo v3 Deck Scroll.mp4
│   ├── 48 Wattle Grove Promo v2.mp4
│   ├── Q1_Prompts.docx
│   ├── Thumbnail.jpg
│   └── Australian_Property_Source_Presentation (1).pptx
├── 02_Cleaned_Invoices/        (Q2)
│   ├── clean_invoices.py
│   ├── Cleaned_Invoices.csv
│   ├── Change_Log.txt
│   ├── Summary.txt
│   ├── raw_sample_invoices.csv
│   └── raw_sample_payments.csv
└── 03_AI_Workflow_Report/      (Q3)
    └── 03_AI_Workflow_Report.docx
```
