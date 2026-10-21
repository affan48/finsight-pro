# FinSight Pro — 5-to-7 Minute University Practical Demonstration Script

**Audience**: Final-Year Viva Examiners, Technical Reviewers, and Faculty Supervisors  
**Prerequisites**: Run `start-all.bat` from the project root. Browser open at `http://localhost:3000`.  

---

## Step 1: System Initialization & Architecture Verification (Minute 0:00 – 1:00)
1. **Show the Terminal Windows**:
   - Point out that PostgreSQL 16 is running on dedicated port `5433`.
   - Point out FastAPI running on port `8000` with Swagger documentation at `http://127.0.0.1:8000/docs`.
   - Point out Next.js 14 running on port `3000`.
2. **Dashboard Overview**:
   - Open `http://localhost:3000`.
   - Highlight the **Entity Hero**: Entity name (`Apex Technologies Inc.`), Base Currency (`USD`), Fiscal Year start (`January`).
   - Highlight the **Live Accounting Metrics**: Operating Revenue, Total Expenses, Net Profit, and Total Assets. Explain that these are live figures derived directly from committed PostgreSQL ledger entries.

---

## Step 2: Chart of Accounts & Hierarchy (Minute 1:00 – 2:00)
1. Navigate to **Chart of Accounts** (`/accounts`).
2. Show the **Category Tabs** (Asset, Liability, Equity, Revenue, Expense).
3. Demonstrate **Hierarchy**: Click on `1000 Current Assets` to expand nested sub-accounts (`1010 Operating Cash`, `1020 Accounts Receivable`, `1030 Merchandise Inventory`).
4. Demonstrate **Account Validation**:
   - Mention that circular parent-child relationships and duplicate account codes are strictly prevented at both the database and service levels.

---

## Step 3: General Journal & Double-Entry Posting (Minute 2:00 – 3:30)
1. Navigate to **General Journal** (`/journal`).
2. Click **+ New Journal Entry**.
3. Create a realistic transaction:
   - Date: Today.
   - Description: "Consulting Client Retainer Payment".
   - Reference: "INV-2026-99".
   - Line 1: Account `1010 Operating Cash`, Debit `$15,000.00`, Credit `$0.00`.
   - Line 2: Account `4010 Consulting Revenue`, Debit `$0.00`, Credit `$15,000.00`.
4. Point out the **Live Balancing Status Banner**:
   - Show how entering an unequal amount displays a red warning: *"Entry is unbalanced by $X.XX"*.
   - When balanced, it displays: *"Balanced: Total Debits $15,000.00 == Total Credits $15,000.00"*.
5. Click **Save & Post Immediately**.
6. Show the newly created entry in the journal table marked with a green **POSTED** badge. Show that the **Edit** and **Delete** buttons are permanently disabled, proving the immutable audit trail.

---

## Step 4: General Ledger Inspection (Minute 3:30 – 4:15)
1. Navigate to **General Ledger** (`/ledger`).
2. Select account `1010 Operating Cash`.
3. Point out the newly posted `$15,000.00` debit transaction.
4. Show how the **Running Balance** updates chronologically without manual recalculation.

---

## Step 5: Real-Time Financial Statements (Minute 4:15 – 5:15)
1. Navigate to **Trial Balance** (`/trial-balance`):
   - Point out that **Total Debits equal Total Credits** and the difference is `$0.00`.
2. Navigate to **Income Statement** (`/income-statement`):
   - Show that the `$15,000.00` revenue has flowed into Operating Revenue, increasing Net Income.
3. Navigate to **Balance Sheet** (`/balance-sheet`):
   - Show that Total Assets increased by `$15,000.00` and Total Equity increased by `$15,000.00` via Current Period Earnings.
   - Point out the green banner: *"Statement is in Balance: Assets ($X) = Liabilities ($Y) + Equity ($Z)"*.

---

## Step 6: Financial Analysis & Document Exports (Minute 5:15 – 6:15)
1. Navigate to **Financial Analysis** (`/analysis`).
2. Show the **Executive KPI Cards** and the **Rule-Based Health Indicators**:
   - Point out the transparent rule criteria (e.g. *"Net Income > 0"*).
3. Show the **Performance Trends Chart** (Recharts visualization).
4. Show the **Financial Ratios Tab**:
   - Current Ratio, Quick Ratio, Net Profit Margin, Return on Assets, Debt-to-Equity.
5. Click **Export PDF**:
   - Open the downloaded PDF in the browser or PDF viewer.
   - Show the examiners the publication-grade layout with company headers, formatted currency columns, and date stamp.
6. Click **Export Excel**:
   - Show the clean `.xlsx` spreadsheet and highlight the formula-injection protection.

---

## Step 7: The Reversal Test (Minute 6:15 – 7:00)
1. Return to **General Journal** (`/journal`).
2. Locate the `$15,000.00` entry and click **Reverse**.
3. Confirm the reversal dialog.
4. Show the new paired reversal entry created with swapped lines (Debit Revenue `$15,000.00`, Credit Cash `$15,000.00`).
5. Switch back to **Balance Sheet** and **Financial Analysis**:
   - Show that the ledger, statements, and ratios dynamically reverted to their previous state in real-time.
6. **Conclude**: "This demonstrates the mathematical rigor, audit immutability, and end-to-end integration of FinSight Pro."

