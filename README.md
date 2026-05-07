# ⚖️ Verdict_AI

> **Intelligent Court Judgment Analyzer with Human-Verified Action Plans for Government Compliance**

<!-- [![Theme](https://img.shields.io/badge/Theme-11%3A%20Court%20Judgments%20to%20Action%20Plans-blue)](.)
[![Status](https://img.shields.io/badge/Status-Idea%20Phase-yellow)](.)
[![Domain](https://img.shields.io/badge/Domain-Legal%20Tech%20%7C%20GovTech-green)](.)
[![Platform](https://img.shields.io/badge/Platform-CCMS%20Integration-orange)](.) -->

---

## 🧪 Prototype (Next.js + FastAPI)

This repo now includes a working scaffold for a clickable prototype:

- **Frontend**: `frontend/` (Next.js + TypeScript) on `http://localhost:3000`
- **Backend**: `backend/` (FastAPI) on `http://localhost:8000`

### Quickstart (local dev)

Backend:

```bash
cd backend
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```bash
cd frontend
copy .env.example .env.local
npm install
npm run dev
```

### Quickstart (Docker)

```bash
docker compose up --build
```

### Current API contract (prototype)

- `GET /api/health`
- `POST /api/judgments/upload` (multipart PDF upload → text extraction → Gemini JSON extraction → stores DB records)
- `GET /api/judgments/{id}/review` (judgment + extracted elements + action plan)
- `POST /api/judgments/{id}/verify` (Approve/Edit/Reject an extracted element; audit log written)
- `GET /api/dashboard` (returns ONLY verified action plans)

### Prototype scope (what’s next)

- PDF highlighting with bbox overlays (react-pdf + coordinates from extractor)
- NextAuth officer login + `verified_by` attribution in audit logs
- Better deadline calculations (holidays + limitation rules)

## 📌 Table of Contents

- [The Problem](#-the-problem)
- [What Verdict\_AI Solves](#-what-verdict_ai-solves)
- [System Architecture](#-system-architecture)
- [Core Features](#-core-features)
- [How It Works](#-how-it-works)
- [Technical Approach](#-technical-approach)
- [Input & Output](#-input--output)
- [Evaluation Criteria](#-evaluation-criteria)
- [Constraints & Design Philosophy](#-constraints--design-philosophy)
- [Why Verdict\_AI Matters](#-why-verdict_ai-matters)

---

## 🚨 The Problem

Every day, government departments across India receive **hundreds of High Court judgment PDFs** through the **Court Case Monitoring System (CCMS)**. These documents — often spanning **50 to 200 pages** of dense legal text — contain critical directives that demand immediate administrative action.

A single missed compliance deadline or overlooked appeal limitation period can result in:

- 🔴 Contempt of court proceedings
- 💸 Financial penalties against the department
- 📉 Erosion of public trust in governance

### The Current Reality

The existing CCMS integration with the High Court CIS successfully **fetches judgment PDFs automatically** via API — but this is where automation ends. The PDF sits in the system as an **opaque document**, offering no structured insight into what it actually requires from the government.

Government officials are currently expected to:

| Task | Time Cost |
|---|---|
| Manually read multi-page legal judgments | 4–6 hours per judgment |
| Identify scattered directives buried in procedural text | High cognitive load |
| Determine compliance vs. appeal strategy | Requires legal expertise |
| Calculate limitation periods (explicit or inferred) | Risk of error |
| Route actions to the correct department | Manual coordination |

> The margin for error is unacceptable given the stakes involved.

---

## 💡 What Verdict\_AI Solves

Verdict\_AI is **not a replacement for human judgment** in legal matters. It is a **decision support system** that transforms unstructured court judgment PDFs into structured, verifiable, and actionable information — while maintaining **complete human oversight** at every critical juncture.

The system addresses **four interconnected problems**:

### 1. 📄 The Extraction Problem
Court judgments follow no standardized format. Critical directives may appear in the operative portion, within reasoning, or scattered across paragraphs. Verdict\_AI identifies and extracts all key information automatically, with every element tagged to its exact source location.

### 2. 🧠 The Interpretation Problem
Extraction alone is insufficient. Officers need to understand what the judgment *means* for their department. Verdict\_AI generates a structured preliminary action plan — not legal advice, but organized information that helps officers immediately grasp what demands their attention.

### 3. ✅ The Verification Problem
No extracted data and no generated action plan enters the official record **without explicit human verification**. This is where Verdict\_AI fundamentally differs from systems that prioritize automation over accuracy.

### 4. 📊 The Visibility Problem
Decision-makers need a reliable view of pending compliance requirements across their jurisdiction. The dashboard displays **only human-verified action plans** — a trusted single source of truth.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CCMS Integration                         │
│              (High Court CIS → Judgment PDF via API)            │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   STEP 1: EXTRACT                               │
│                                                                 │
│  • OCR preprocessing (scanned PDFs)                            │
│  • Rule-based parsing (case numbers, dates)                    │
│  • LLM analysis (directions, reasoning, inferred timelines)    │
│  • Confidence scoring per extracted element                    │
│  • Source-location tagging in original PDF                     │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                  STEP 2: GENERATE ACTION PLAN                  │
│                                                                 │
│  • Categorize: Compliance / Appeal / Legal Consultation        │
│  • Identify nature of action (financial, policy, records...)   │
│  • Calculate deadlines & working days remaining                │
│  • Map to responsible department(s)                            │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              STEP 3: HUMAN VERIFICATION (Mandatory)            │
│                                                                 │
│  • Side-by-side view: extracted data + source PDF highlights   │
│  • Confidence scores displayed per element                     │
│  • Officer actions: Approve / Edit / Reject                    │
│  • Full audit trail (who verified what and when)               │
│                                                                 │
│  ⛔ Only verified records proceed                               │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   STEP 4: DASHBOARD                            │
│                                                                 │
│  • Department-wise view of verified action plans               │
│  • Deadline urgency indicators                                 │
│  • Action type categorization                                  │
│  • Reliable single source of truth for decision-makers         │
└─────────────────────────────────────────────────────────────────┘
```

---

## ✨ Core Features

### 🔍 Intelligent Extraction Engine
- Processes both **digitally generated PDFs** and **scanned documents** (via OCR)
- Extracts case metadata, party details, court directions, and limitation periods
- Every extracted element is tagged with its **exact source location** in the PDF
- **Confidence scores** assigned based on clarity and explicitness of source text

### 📋 AI-Assisted Action Plan Generation
- Categorizes required government response:
  - ✅ **Compliance** — administrative action required
  - ⚖️ **Appeal Consideration** — legal challenge may be appropriate
  - 🔎 **Further Legal Consultation** — ambiguous or complex orders
- Identifies nature of action: financial disbursement, policy modification, record submission, etc.
- Calculates **working days remaining** where limitation periods apply
- Maps actions to the **responsible department(s)**

### 🛡️ Human-in-the-Loop Verification
- **No data enters the official record without human approval**
- Split-screen interface: extracted data alongside highlighted PDF passages
- Officers can **Approve**, **Edit**, or **Reject** each extracted element independently
- Complete **audit trail** maintained for accountability and compliance

### 📊 Verified-Only Dashboard
- Displays **only human-approved action plans** — never raw AI output
- Department-wise filtering and sorting
- Deadline-based urgency prioritization
- Clean, reliable information for senior decision-makers

---

## 🔄 How It Works

### Phase 1 — Judgment Ingestion
When a judgment PDF is automatically fetched into CCMS from the High Court CIS, Verdict\_AI is triggered. The document is preprocessed — OCR is applied for scanned documents, and the text is prepared for extraction.

### Phase 2 — Extraction & Analysis
The extraction pipeline runs in two layers:
- **Rule-based parsing** handles structured elements (case numbers, dates, bench composition)
- **Large Language Model analysis** handles unstructured content (directions, reasoning, inferred timelines, responsible parties)

Each extracted data point is assigned a confidence score and linked to the precise passage in the source PDF.

### Phase 3 — Action Plan Generation
Based on extracted information, the system generates a structured action plan. This includes categorizing the type of response required, identifying applicable deadlines (explicit from the judgment or inferred from legal provisions), and mapping the action to the correct government department.

### Phase 4 — Human Verification
The draft extraction and action plan are presented to a designated officer through a verification interface. The officer reviews each element side-by-side with the highlighted source passage and takes one of three actions: **Approve**, **Edit**, or **Reject**. A typical judgment can be verified in **10–15 minutes** — compared to 4–6 hours of manual reading — because the relevant information is already organized.

### Phase 5 — Dashboard & Tracking
Only verified records appear on the dashboard. Department heads and decision-makers see a clean, reliable view of pending compliance requirements, sorted by urgency and actionability.

---

## 🛠️ Technical Approach

| Component | Approach |
|---|---|
| **Document Ingestion** | API integration with CCMS; PDF preprocessing pipeline |
| **OCR** | Optical character recognition for scanned judgment copies |
| **Structured Extraction** | Rule-based parsing for metadata (case number, date, bench) |
| **Semantic Extraction** | LLM analysis for directions, reasoning, inferred timelines |
| **Confidence Scoring** | Per-element scoring based on source explicitness |
| **Action Plan Generation** | Legal domain knowledge + LLM categorization |
| **Verification UI** | Split-screen PDF viewer with highlighted passages |
| **Audit Trail** | Timestamped logs of reviewer identity and actions |
| **Dashboard** | Verified-only display with department and deadline filters |

---

## 📥 Input & Output

### Input
- Court judgment PDFs fetched via CCMS–CIS integration
  - Multi-page (typically 50–200 pages)
  - Complex, inconsistent legal formatting
  - Both digitally generated and scanned documents

### Output

| Output Type | Description |
|---|---|
| **Structured Extracted Data** | Case details, parties, directions, deadlines, responsible departments — all source-linked and confidence-scored |
| **AI-Assisted Action Plan** | Categorized response type, nature of action, calculated timelines, department mapping |
| **Human-Verified Records** | Approved, audited extractions with reviewer identity and timestamp |
| **Compliance Dashboard** | Verified-only view, department-wise, deadline-sorted, decision-maker ready |

---

## 📏 Evaluation Criteria

| Criterion | What It Measures |
|---|---|
| **Accuracy of Extraction** | Correctness and completeness of extracted case details, directions, and timelines |
| **Quality of Action Plan** | Relevance and usefulness of categorized response recommendations |
| **Effectiveness of Verification** | Usability of the verification interface; reduction in officer review time |
| **Dashboard Clarity** | Ease of use for decision-makers; reliability of displayed information |

---

## 🚧 Constraints & Design Philosophy

- **Must handle complex, inconsistent legal PDFs** — no reliance on fixed document structure
- **Outputs must be explainable and verifiable** — every AI output is traceable to a source passage
- **Focus on decision support, not full automation** — human judgment is preserved and mandatory
- **No unverified data enters the official record** — the verification gate is non-negotiable

> Verdict\_AI is built on a core principle: **AI amplifies human oversight, it does not replace it.**

---

## 🎯 Why Verdict\_AI Matters

The value of Verdict\_AI is not in removing humans from the compliance process — it is in **making human oversight feasible at scale**.

- When an officer can verify a structured extraction in **minutes** rather than reading an entire judgment for **hours**, they can actually review every case that demands attention.
- When **confidence scores** flag uncertain extractions, human expertise is directed where it is most needed.
- When dashboards show **only verified information**, decision-makers can trust what they see.

The result: fewer missed deadlines, fewer contempt proceedings, and a government compliance workflow that is faster, more accountable, and more reliable.

---

## 🏷️ Theme

**Theme 11: From Court Judgments to Verified Action Plans**
*Centre for e-Governance — Court Case Monitoring System (CCMS)*

---

*Last updated: May 7, 2026*
