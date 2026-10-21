# FinSight Pro — End-User Operations Manual

---

## 1. System Startup Instructions

### 1.1 One-Click Windows Launch
1. Navigate to the project root: `C:\Users\Brandimg2go\Desktop\finsight pro`.
2. Double-click `start-all.bat`.
3. The launcher executes three automated validation steps:
   - **Step 1**: Starts the dedicated PostgreSQL 16 database on port `5433` (verifying health with `pg_isready`).
   - **Step 2**: Launches the FastAPI Python backend on port `8000` (polling `/health` until HTTP 200 is confirmed).
   - **Step 3**: Launches the Next.js frontend development server on port `3000`.
4. Open your browser and navigate to:
   - **Frontend UI**: [http://localhost:3000](http://localhost:3000)
   - **Backend Interactive API**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 1.2 Clean System Shutdown
When work is complete, double-click `stop-all.bat` to safely terminate server instances.

---

## 2. Navigating the User Interface

The application interface consists of a persistent left-hand sidebar navigation:
- **Finance Dashboard** (`/`): Executive overview of corporate profile, live P&L and Balance Sheet KPIs, account statistics, and GAAP category distributions.
- **Chart of Accounts** (`/accounts`): Master ledger directory with hierarchical tree view, category filtering, search, and account configuration.
- **General Journal** (`/journal`): Double-entry transaction creation, line balancing, posting, and reversals.
- **General Ledger** (`/ledger`): Transaction detail records with running balances for every account.
- **Trial Balance** (`/trial-balance`): Equal debit/credit audit report with as-of date filters and zero-balance toggle.
- **Income Statement** (`/income-statement`): P&L statement reporting Revenue, Cost of Goods Sold, Gross Profit, and Net Income.
- **Balance Sheet** (`/balance-sheet`): Statement of Financial Position enforcing $Assets = Liabilities + Equity$.
- **Financial Analysis** (`/analysis`): Quantitative ratio cards (Liquidity, Profitability, Solvency, Efficiency), performance trend charts, rule-based health checks, and period comparison statements.
- **Company Settings** (`/settings`): Entity profile management, base currency, and fiscal year calendar.

---

## 3. Core Accounting Workflows

### 3.1 Creating & Posting a Journal Entry
1. Navigate to **General Journal** from the sidebar.
2. Click **+ New Journal Entry**.
3. Select the accounting **Transaction Date**, enter a **Description** (e.g. "Software Subscription Invoice"), and optional **Reference** (e.g. "INV-1029").
4. Add line items:
   - Line 1: Select `1010 Operating Cash`, enter Debit amount `12,000.00`.
   - Line 2: Select `4010 Subscription Revenue`, enter Credit amount `12,000.00`.
5. Observe the live **Balance Status** banner at the bottom of the modal:
   - Total Debits: `$12,000.00` | Total Credits: `$12,000.00` | Difference: `$0.00` (Green balanced badge).
6. Click **Save & Post Immediately**. The transaction is permanently locked into the ledger.

### 3.2 Executing a Journal Reversal
1. Find any posted transaction in the **General Journal** table.
2. Click the **Reverse** button on the right-hand action column.
3. Confirm the reversal dialog.
4. The system automatically creates a reciprocal entry with swapped debits and credits, permanently linking both transactions for auditor inspection.

### 3.3 Exporting Financial Statements
On each of the reporting pages (**Trial Balance**, **Income Statement**, **Balance Sheet**, or **Financial Analysis**):
- To download a publication-grade PDF report: Click the red **Export PDF** button in the top action bar.
- To download an Excel workbook: Click the green **Export Excel** button.
- Files download directly to your local `Downloads` directory.

