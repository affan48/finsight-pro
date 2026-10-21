# AI Feature User Guide – FinSight Pro Phase 2

---

## Overview
FinSight Pro now ships with an **Explainable AI‑assisted financial intelligence suite**. All AI‑driven capabilities are deterministic, auditable, and scoped to the currently selected company. The following UI pages are available from the left‑hand navigation sidebar:

| Page | Purpose | Key Interactions |
|------|---------|------------------|
| **/ai‑insights** | Executive health dashboard with AI‑generated trend commentary. | Toggle KPI cards, view natural‑language insight snippets, export to PDF. |
| **/smart‑audit** | LedgerLens forensic audit engine. | Run scans, browse findings, view evidence Dossier, change review status, launch impact simulation. |
| **/financial‑twin** | What‑If simulation sandbox (Digital Twin). | Select a preset scenario, adjust parameters, view before/after financial statements, download PDF report. |
| **/ask‑finsight** | Conversational assistant (English + Roman Urdu). | Type a question, receive a fact‑based answer with source citations and verified figures. |

---

## 1. Getting Started
1. Open the application (`http://localhost:3000`).
2. Log in using the demo credentials provided in `backend/.env` (or your own company account).
3. The *Company* selector in the top‑right dropdown determines the data scope for all AI features.

---

## 2. Using the AI Assistant (/ask‑finsight)
- **Supported Languages**: Plain English and Roman Urdu (e.g., `"Pichlay maheenay ka profit kitna tha?"`).
- **How it works**: The query is routed to `financial_question_service` which selects a deterministic backend tool (e.g., *balance sheet query*, *ratio lookup*) and returns a response. No LLM generates numbers; all figures come from the database.
- **Safety features**: Prompt‑injection shield, SQL‑injection sanitisation, and a whitelist of allowed operations.

### Example Queries
```
What was the net income for Q1 2024?
Pichlay maheenay ka cash balance kya tha?
Show me the current debt‑to‑equity ratio.
```
The assistant replies with:
- A concise answer.
- A citation button linking to the underlying API endpoint (`/api/v1/reports/...`).
- A **Verified** badge if the answer was derived from a deterministic service.

---

## 3. Running a LedgerLens Audit (/smart‑audit)
1. Click **Run Scan** – optionally filter by date range or account.
2. The backend creates an `AuditScan` record and executes the six rule‑based checks.
3. Findings appear in a paginated table with columns:
   - **Severity** (LOW/MEDIUM/HIGH)
   - **Type** (DUPLICATE, OUTLIER, …)
   - **Evidence** (download CSV/SQL snippet)
   - **Status** (REQUIRES_REVIEW → …)
4. Select a finding and click **Open Review** to change its status and add comments.
5. Click **Impact Simulation** to see the financial effect of correcting the issue (in‑memory only).

---

## 4. Exploring the Financial Digital Twin (/financial‑twin)
- Choose a **Scenario** from the dropdown (e.g., *Revenue Growth*).
- Adjust parameters using the slider or numeric input.
- Press **Run Simulation**.
- The UI shows side‑by‑side **Before** and **After** balance‑sheet / income‑statement snapshots, a variance bar chart, and key‑ratio changes.
- Download a PDF report summarising the simulation.

All simulations respect the accounting equation; if a scenario would break double‑entry, the service returns an error explaining the violation.

---

## 5. Exporting AI‑Generated Reports
Both the *AI Insights* page and the *Simulation* modal provide an **Export PDF** button. Reports are generated with `ReportLab` and include:
- Company header & logo.
- Timestamp and user ID.
- Source data tables.
- AI‑generated natural‑language commentary (for insights only).

---

## 6. Permissions & Auditing
- Every AI operation records the invoking `user_id` and `company_id` in the audit log (`audit_review_histories`).
- System admins can view a full **API usage audit** under `/admin/audit-logs` (not part of the UI but available via the backend).

---

## 7. Troubleshooting
| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| No findings after a scan | Scan filter excludes posted entries | Ensure **Include Posted Only** is selected or remove date filters |
| "Insufficient data" on ML layer | `scikit‑learn` not installed (expected) | This is normal – Layer 3 is disabled. Use Layer 1/2 results |
| Assistant returns “I don’t know” | Query outside supported scope (e.g., non‑financial) | Re‑phrase to ask about balances, ratios, dates, or transactions |

---

## 8. Reference
- Backend API docs: `http://127.0.0.1:8000/docs`
- Source code location: `backend/app/services/*_service.py`
- Full documentation suite under `docs/`.

---

*Enjoy exploring the AI‑enhanced financial intelligence platform!*
