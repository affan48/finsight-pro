# FinSight Pro — Project Overview & Academic Specification

**Project Title**: FinSight Pro — Enterprise Financial Accounting and Quantitative Performance Analysis System  
**Academic Level**: University Final-Year Computer Science / Software Engineering Capstone Project  
**Author**: FinSight Pro Engineering Team  
**System Status**: Production-Ready Single-Tenant Prototype  
**Date**: October 2026  

---

## 1. Problem Statement

Small-to-medium enterprises (SMEs) and modern tech startups face a dichotomy in financial management:
1. **Entry-level bookkeeping tools** (e.g., spreadsheets, basic invoicing apps) lack atomic double-entry validation, resulting in unclosed journal imbalances, corrupted transaction histories, and non-compliance with Generally Accepted Accounting Principles (GAAP).
2. **Enterprise Resource Planning (ERP) systems** (e.g., SAP, Oracle NetSuite) are prohibitively complex, expensive, and require dedicated consulting teams to deploy.

Furthermore, traditional bookkeeping tools lack integrated quantitative ratio analysis, deterministic financial health checks, and modern web data visualization, forcing financial controllers to export raw numbers to unverified spreadsheets for executive presentation.

---

## 2. Project Objectives

FinSight Pro was designed and engineered from the ground up to bridge this gap:
- **Enforce GAAP Double-Entry Bookkeeping**: Ensure that no single-sided or unbalanced financial transaction can ever enter the general ledger.
- **Provide Immutable Audit Trails**: Prohibit destructive edits or deletions of posted transactions; corrections must occur via authenticated reversal journal entries.
- **Guarantee Monetary Precision**: Eliminate floating-point rounding errors through arbitrary-precision decimal representations (`Decimal` in Python, `NUMERIC(18,4)` in PostgreSQL).
- **Automate Real-Time Financial Statements**: Dynamically construct Trial Balance, Income Statement (P&L), and Statement of Financial Position (Balance Sheet) directly from posted ledger records.
- **Deliver Quantitative Executive Analysis**: Provide 13 industry-standard financial ratios across Liquidity, Profitability, Solvency, and Efficiency, accompanied by rule-based health indicators and period comparison statements.
- **Enable Enterprise Report Exports**: Generate high-resolution vector PDF reports via ReportLab and formatted Excel spreadsheets via openpyxl with automated formula injection protection.

---

## 3. Technology Stack

### 3.1 Backend & Architecture
- **Language**: Python 3.12
- **Framework**: FastAPI (high-performance asynchronous ASGI web framework)
- **Validation**: Pydantic v2 (strict type enforcement and serialization)
- **ORM**: SQLAlchemy 2 (typed Declarative Mappings and explicit transaction boundaries)
- **Database Migrations**: Alembic
- **Document Generation**: ReportLab 5.0 (PDF rendering) and openpyxl 3.1 (Excel spreadsheets)
- **Testing**: Pytest & HTTPX TestClient (82 automated tests, 100% pass rate)

### 3.2 Frontend & Interface
- **Framework**: Next.js 14 (React Server and Client Components via App Router)
- **Language**: TypeScript 5 (strict typing across all interfaces)
- **Styling**: Tailwind CSS (clean enterprise corporate palette)
- **Visualization**: Recharts (interactive responsive area and bar performance charts)
- **Iconography**: Lucide React

### 3.3 Database & Infrastructure
- **RDBMS**: PostgreSQL 16 (dedicated local instance on port `5433`)
- **Isolation**: Separate `finsight_pro` development database and `finsight_pro_test` regression database
- **OS Automation**: Zero-configuration Windows batch launchers (`start-all.bat`, `start-db.bat`, `stop-all.bat`)

---

## 4. System Capabilities by Module

1. **Company Profile & Configuration**:
   - Multi-field entity tracking (Name, Legal Name, Tax ID, Reporting Currency, Fiscal Year Start Month, Timezone).
2. **Chart of Accounts (COA)**:
   - 5 standard GAAP categories: Asset, Liability, Equity, Revenue, Expense.
   - Multi-level parent-child tree hierarchy with cycle detection.
   - Postable vs. Header summary node segregation.
3. **General Journal**:
   - Multi-line balanced transactions with line-level accounts and descriptions.
   - Draft vs. Posted lifecycle with atomic state transitions.
   - Immutable posted entries with cryptographic UUID referencing.
   - Reversal journal engine with automatic debits/credits inversion.
4. **General Ledger**:
   - Chronological transaction audit trail for every postable account.
   - Dynamic calculation of opening balance, running balance, and closing balance.
   - Category-aware normal balance presentation (Debit-normal vs. Credit-normal).
5. **Core Financial Statements**:
   - **Trial Balance**: Verification of equal debits and credits across all ledger accounts.
   - **Income Statement**: Revenue, Cost of Goods Sold, Gross Profit, Operating Expenses, and Net Income.
   - **Balance Sheet**: Assets = Liabilities + Stockholders' Equity (including current period and prior-year unclosed earnings).
6. **Financial Analysis & Dashboard**:
   - 13 financial ratios with safe zero-denominator division and disclosures.
   - Rule-based deterministic financial health indicators (strictly transparent, non-AI).
   - Period-over-period comparative financial statements (Flows vs. Snapshots).
   - Historical performance charts and executive KPI summaries.
7. **Document Export Engine**:
   - One-click PDF report export with corporate header, pagination, and clean tables.
   - One-click Excel export with formatted currencies, autofit columns, and formula injection sanitization.

