# FinSight Pro — System Architecture & Engineering Design

---

## 1. High-Level Architectural Diagram

```
+-------------------------------------------------------------------------+
|                          CLIENT BROWSER LAYER                           |
|                      Next.js 14 App Router (React)                      |
|                                                                         |
|  +--------------------+  +--------------------+  +-------------------+  |
|  | Executive Dashboard|  | Financial Analysis |  | Reports & Exports |  |
|  | (Live P&L / BS KPI)|  | (Recharts & Ratios)|  | (PDF/Excel Action)|  |
|  +--------------------+  +--------------------+  +-------------------+  |
|  +--------------------+  +--------------------+  +-------------------+  |
|  | Chart of Accounts  |  |  General Journal   |  |  General Ledger   |  |
|  | (Hierarchy Tree)   |  | (Balanced Posting) |  | (Running Balances)|  |
|  +--------------------+  +--------------------+  +-------------------+  |
+------------------------------------+------------------------------------+
                                     |
                         HTTP / REST API (JSON)
                         Default: 127.0.0.1:8000
                                     |
+------------------------------------v------------------------------------+
|                         BACKEND SERVICE LAYER                           |
|                           FastAPI & Python 3.12                         |
|                                                                         |
|  +-------------------------------------------------------------------+  |
|  | API Routing Layer (/api/v1)                                       |  |
|  | /companies  /accounts  /journal-entries  /ledger  /reports        |  |
|  | /analysis   /exports                                              |  |
|  +-------------------------------------------------------------------+  |
|  | Pydantic v2 Schemas (Strict Types, Serialization & Validation)    |  |
|  +-------------------------------------------------------------------+  |
|  | Domain Business Logic Services                                    |  |
|  | - account_service.py       - journal_service.py                   |  |
|  | - ledger_service.py        - report_service.py                    |  |
|  | - financial_analysis_service.py                                   |  |
|  | - export_service.py (ReportLab 5.0 + openpyxl 3.1)                |  |
|  +-------------------------------------------------------------------+  |
|  | SQLAlchemy 2 ORM Layer (Declarative Models & Session Management)  |  |
+------------------------------------+------------------------------------+
                                     |
                       psycopg 3 / Native Connection
                          Default: 127.0.0.1:5433
                                     |
+------------------------------------v------------------------------------+
|                        PERSISTENCE DATA LAYER                           |
|                            PostgreSQL 16                                |
|                                                                         |
|  - companies             - accounts (Hierarchy, Unique Codes)           |
|  - journal_entries       - journal_lines (NUMERIC(18,4))                |
|  - alembic_version       - PostgreSQL ACID Isolation & Indices          |
+-------------------------------------------------------------------------+
```

---

## 2. Layered Component Responsibilities

### 2.1 Presentation Layer (Frontend)
- **Framework**: Next.js 14 App Router.
- **Client Components (`'use client'`)**: Used for interactive state, date filtering, live modal forms, chart rendering, and binary file downloads.
- **API Client Layer (`src/lib/api.ts`)**: Centralized HTTP client wrapping `fetch` with error interception, JSON serialization, and dynamic `Content-Disposition` binary blob file streaming.
- **Type Safety (`src/types/finance.ts`)**: Full TypeScript interfaces matching backend Pydantic models.

### 2.2 Application & Service Layer (Backend)
- **Dependency Injection**: FastAPI `Depends(get_db)` provides per-request database sessions with automatic commit/rollback safety.
- **Tenant Scope Resolution (`app.api.deps.get_current_company`)**: Resolves entity via `X-Company-Id` header with automatic fallback to the default company.
- **Accounting Engine**:
  - `journal_service.py`: Enforces double-entry equality ($\sum \text{Debits} = \sum \text{Credits}$), non-zero amounts, active postable account rules, and immutable locking upon posting.
  - `ledger_service.py`: Derives transaction ledgers and calculates cumulative running balances on the fly using SQL aggregation and Python `Decimal`.
  - `report_service.py`: Assembles Trial Balance, Income Statement, and Balance Sheet using strictly posted journal entries.
  - `financial_analysis_service.py`: Implements zero-division-safe ratio calculations, periodic variances, and deterministic health checks.
  - `export_service.py`: Streams in-memory binary PDF (via ReportLab flowable elements) and Excel documents (via openpyxl worksheets).

### 2.3 Data Persistence Layer (Database)
- **PostgreSQL 16**: Hosted on dedicated port `5433`.
- **Arbitrary Precision Arithmetic**: All financial amounts use `NUMERIC(18,4)`.
- **Relational Integrity**:
  - `journal_entries.id` foreign key cascade to `journal_lines.journal_entry_id`.
  - `accounts.parent_id` self-referential foreign key for tree hierarchies.
  - Unique constraint on `(company_id, entry_number)` and `(company_id, code)`.

---

## 3. Data Flow: From Transaction to Executive Export

```mermaid
sequenceDiagram
    autonumber
    actor User as Financial Controller
    participant UI as Next.js 14 Frontend
    participant API as FastAPI Router
    participant JS as Journal Service
    participant DB as PostgreSQL 16
    participant RS as Report Service
    participant ES as Export Service

    User->>UI: Create & Post Journal Entry
    UI->>API: POST /api/v1/journal-entries (lines, debits, credits)
    API->>JS: post_journal_entry(entry_id)
    JS->>JS: Validate: Debits == Credits & All Accounts Postable
    JS->>DB: UPDATE status='POSTED', posted_at=NOW()
    DB-->>API: 200 OK (Posted Entry)
    API-->>UI: Journal Posted Successfully

    User->>UI: Request Balance Sheet Export
    UI->>API: GET /api/v1/exports/balance-sheet/pdf
    API->>RS: get_balance_sheet(as_of_date)
    RS->>DB: Query posted lines grouped by Account Type
    DB-->>RS: Cumulative Asset, Liability, Equity & Nominal lines
    RS->>RS: Verify Assets == Liabilities + Equity
    RS->>ES: export_balance_sheet_pdf(report)
    ES-->>API: Binary PDF Stream (%PDF...)
    API-->>UI: 200 OK (Content-Disposition: attachment)
    UI-->>User: File Saved to Local Disk
```

---

## 4. Startup & Execution Architecture

FinSight Pro provides a unified Windows batch orchestration:
1. `start-all.bat`:
   - Calls `start-db.bat` to detect and launch PostgreSQL on port `5433`. Checks for stale `postmaster.pid` from unexpected power cuts.
   - Starts FastAPI backend (`uvicorn app.main:app --port 8000`) and polls `http://127.0.0.1:8000/health`.
   - Starts Next.js frontend (`npm run dev`) and opens browser to `http://localhost:3000`.
2. `stop-all.bat`: Safely halts background server processes without corrupting the PostgreSQL data directory.

