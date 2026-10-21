# FinSight Pro — LedgerLens AI & Intelligent Financial Architecture

---

## 1. Executive Summary & Vision

**FinSight Pro Phase 2** transforms traditional accounting software into an **Explainable Financial Intelligence Platform**. Unlike standard software that passively records debit and credit transactions, FinSight Pro actively supervises ledger integrity through automated forensic auditing, projects the business impact of discrepancies, simulates strategic decisions via a Financial Digital Twin, and provides conversational natural language answers grounded strictly in verified ledger data.

### Core Philosophy
1. **Explainability Over Black Boxes**: Financial audit findings must be justified with mathematical evidence, historical baselines, and accounting citations.
2. **Zero False Hallucinations**: Conversational AI must not invent numbers. All queries resolve through deterministic tool execution.
3. **Ledger Immutability**: All simulations (hypothetical reversals, what-if scenarios) operate 100% in-memory without polluting the immutable General Ledger.

---

## 2. High-Level Architecture Diagram

```
+-----------------------------------------------------------------------------------+
|                              PRESENTATION LAYER                                    |
|                       Next.js 14 App Router + Tailwind CSS                        |
|                                                                                   |
|  +--------------------+  +--------------------+  +-----------------------------+  |
|  | /ai-insights       |  | /smart-audit       |  | /financial-twin             |  |
|  | AI Executive Hub   |  | Forensic Auditor   |  | What-If Scenario Simulator  |  |
|  | Health & Forecast  |  | Evidence Inspector |  | Balance Sheet Twin          |  |
|  +--------------------+  +--------------------+  +-----------------------------+  |
|  +-----------------------------------------------------------------------------+  |
|  | /ask-finsight — Conversational Natural Language Assistant (EN / Roman Urdu)  |  |
|  +-----------------------------------------------------------------------------+  |
+-----------------------------------------+-----------------------------------------+
                                          | JSON over HTTPS
                                          v
+-----------------------------------------------------------------------------------+
|                           APPLICATION & AI SERVICE LAYER                           |
|                               FastAPI & Python 3.12                               |
|                                                                                   |
|  +-----------------------------------------------------------------------------+  |
|  | API Routing: /api/v1/audit  |  /api/v1/simulations  |  /api/v1/ai            |  |
|  +-----------------------------------------------------------------------------+  |
|                                                                                   |
|  +---------------------------+  +---------------------------+  +---------------+  |
|  |   MODULE A, B, C:         |  |   MODULE D:               |  |   MODULE E:   |  |
|  |   LedgerLens Smart Audit  |  |   Audit-to-Impact         |  |   Financial   |  |
|  |   - 6 Core Audit Rules    |  |   - Reversal Delta Math   |  |   Digital     |  |
|  |   - Layered Anomaly Det.  |  |   - In-Memory P&L & BS    |  |   Twin        |  |
|  |   - Evidence Dossier Gen  |  |   - Working Capital Shift |  |   - 10 Types  |  |
|  |   - Status State Machine  |  |   - Zero DB Mutation      |  |   - A = L + E |  |
|  +---------------------------+  +---------------------------+  +---------------+  |
|                                                                                   |
|  +-----------------------------------------------------------------------------+  |
|  |   MODULE G: Ask FinSight Financial Question Answering Service                |  |
|  |   - Dual-Language Intent Matcher (English + Roman Urdu)                     |  |
|  |   - Prompt Injection & Jailbreak Defense Shield                             |  |
|  |   - Direct Tool Dispatcher to Deterministic Core Services                   |  |
|  +-----------------------------------------------------------------------------+  |
+-----------------------------------------+-----------------------------------------+
                                          | SQLAlchemy 2 (ORM)
                                          v
+-----------------------------------------------------------------------------------+
|                             PERSISTENCE & DATA LAYER                              |
|                              PostgreSQL 16 (Port 5433)                            |
|                                                                                   |
|  +---------------------+  +---------------------+  +---------------------------+  |
|  | audit_scans         |  | audit_findings      |  | audit_review_histories    |  |
|  | (Scan scope & run)  |  | (Issues & evidence) |  | (Audit trail & workflow)  |  |
|  +---------------------+  +---------------------+  +---------------------------+  |
|  +----------------------------------------------+  +---------------------------+  |
|  | simulation_scenarios (What-if storage)       |  | Core Tables: Journal,     |  |
|  |                                              |  | Ledger, Accounts, Co.    |  |
|  +----------------------------------------------+  +---------------------------+  |
+-----------------------------------------------------------------------------------+
```

---

## 3. Component Breakdown

### 3.1 Module A & B: LedgerLens Smart Audit & Layered Anomaly Detection
- **`audit_rules_service.py`**: Executes deterministic audit heuristics across posted journal lines:
  - *Duplicate Entry Detection*: Matches identical accounts, identical amounts, identical transaction dates or reference identifiers.
  - *Statistical Outlier Analysis (IQR & MAD)*: Evaluates transaction magnitudes per account against Median Absolute Deviation ($MAD$) and Interquartile Range ($IQR = Q_3 - Q_1$), flagging points beyond $Q_3 + 1.5 \times IQR$ or $Q_3 + 3.0 \times IQR$.
  - *High-Frequency Velocity Spikes*: Detects account bursts exceeding $3\times$ the daily average posting rate.
  - *Round Amount Clustering*: Flags transactions ending in `,000` or `,000,000` that diverge from standard commercial pricing.
  - *Unusual Journal Reversals*: Identifies manual reversing entries executed over 30 days post-issuance or without cross-reference citations.
  - *Period-End Volume Clustering*: Detects statistical concentrations of entries booked within the final 72 hours of a financial reporting period.
- **`anomaly_detection_service.py`**: Provides 3-tier anomaly confidence:
  - `LAYER 1 (Rule-Based)`: Exact constraint violations.
  - `LAYER 2 (Statistical)`: Non-parametric distributions ($IQR, MAD, Z$-score equivalents).
  - `LAYER 3 (Machine Learning)`: Transparently reports `INSUFFICIENT_DATA` or `ML_LIBRARY_NOT_CONFIGURED` when scikit-learn is absent, preventing misleading predictive assertions.

### 3.2 Module C: Explainable Audit Review Workflow
- **`audit_service.py`**: Implements a five-state audited lifecycle:
  $$\text{REQUIRES\_REVIEW} \longrightarrow \text{UNDER\_REVIEW} \longrightarrow \begin{cases} \text{CONFIRMED\_ISSUE} \\ \text{DISMISSED} \end{cases} \longrightarrow \text{RESOLVED}$$
- Every state mutation requires an audit reason and records user ID, prior status, new status, and timestamp in `audit_review_histories`.

### 3.3 Module D: Audit-to-Impact Explorer
- **`financial_impact_service.py`**: Inverts suspect journal line items in an isolated in-memory buffer:
  $$\text{Adjusted P\&L} = \text{Current P\&L} - \Delta \text{Revenue} + \Delta \text{Expense}$$
  $$\text{Adjusted Assets} = \text{Current Assets} - \Delta \text{Asset Deletions}$$
- Computes exact before-and-after variance for Net Income, Total Assets, Total Liabilities, Working Capital, and Current Ratio.

### 3.4 Module E & F: Financial Digital Twin & What-If Engine
- **`financial_simulation_service.py`**: Deterministic simulation of strategic business moves:
  - Revenue Expansion / Contraction ($\pm X\%$)
  - COGS / Margin Inflation
  - Fixed Asset Capital Expenditure (CapEx) funded by Cash or Debt
  - Operating Expense (OpEx) Restructuring
  - Debt Financing vs. Principal Amortization
  - Equity Injections & Working Capital Strains
- Strict Double-Entry Equation Invariant:
  $$\Delta \text{Assets} = \Delta \text{Liabilities} + \Delta \text{Equity}$$
  If this invariant is violated by more than $0.0001$, the simulation is flagged as mathematically non-viable.

### 3.5 Module G: Ask FinSight Natural Language Assistant
- **`financial_question_service.py`**:
  - Secure tool dispatcher routing questions to deterministic micro-services.
  - Understands English and colloquial Roman Urdu (e.g., *"Pichlay maheenay ka munafa kitna hai?"*, *"Cash balance check karo"*).
  - Defense layer detecting SQL injection, prompt leaks, system prompt overrides, and unauthorized commands.

---

## 4. Security & Audit Trail Guarantees

1. **Company Scoping**: Every query, audit run, simulation, and conversational question is scoped by `company_id`. Cross-tenant data leakage is structurally impossible.
2. **Deterministic Calculations**: No monetary figure is calculated with floating-point math; Python `Decimal` with rounding `ROUND_HALF_UP` is enforced across all services.
3. **Zero Mutation Simulations**: Neither What-If scenarios nor Impact simulations insert, update, or delete actual `journal_entries` or `general_ledger` rows.

