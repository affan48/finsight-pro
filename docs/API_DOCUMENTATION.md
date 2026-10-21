# FinSight Pro — RESTful API Specification (v1)

**Base URL**: `http://127.0.0.1:8000/api/v1`  
**Tenant Scoping Header**: `X-Company-Id` (UUID, Optional — defaults to primary entity)  
**Content-Type**: `application/json` (unless binary export)  

---

## 1. Company Endpoints (`/companies`)

### `GET /companies/current`
Retrieves currently selected company details.
- **Response `200 OK`**:
  ```json
  {
    "id": "29d2f23e-d61d-4acc-b16c-f90075210bc2",
    "name": "Apex Technologies Inc.",
    "legal_name": "Apex Technologies Inc.",
    "currency": "USD",
    "fiscal_year_start_month": 1,
    "tax_id": "98-4421990",
    "timezone": "America/New_York"
  }
  ```

### `PUT /companies/{id}`
Updates company settings.
- **Request Body**:
  ```json
  {
    "name": "Apex Technologies Inc.",
    "currency": "USD",
    "fiscal_year_start_month": 1,
    "tax_id": "98-4421990"
  }
  ```

---

## 2. Chart of Accounts Endpoints (`/accounts`)

### `GET /accounts`
Lists accounts with search and filtering.
- **Query Parameters**:
  - `type` (optional): `ASSET`, `LIABILITY`, `EQUITY`, `REVENUE`, `EXPENSE`
  - `is_active` (optional): `true` / `false`
  - `is_postable` (optional): `true` / `false`
  - `search` (optional): string match on name or code

### `POST /accounts`
Creates a new account.
- **Request Body**:
  ```json
  {
    "code": "1010",
    "name": "Operating Cash",
    "type": "ASSET",
    "is_postable": true,
    "parent_id": null,
    "description": "Primary operating bank account"
  }
  ```

### `GET /accounts/tree`
Returns the hierarchical account tree with nested children.

---

## 3. General Journal Endpoints (`/journal-entries`)

### `GET /journal-entries`
Lists journal entries with status and date filtering.

### `POST /journal-entries`
Creates a new draft (or immediately posted) journal entry.
- **Request Body**:
  ```json
  {
    "date": "2026-10-21",
    "description": "Office Supplies Expense",
    "reference": "INV-8821",
    "auto_post": true,
    "lines": [
      {
        "account_id": "5fa23b81-c3b0-4665-9856-11f81c969b91",
        "debit": "450.00",
        "credit": "0.00",
        "description": "Printer ink and paper"
      },
      {
        "account_id": "8bb51d92-2a78-4ef1-bb03-aa99b412e0f4",
        "debit": "0.00",
        "credit": "450.00",
        "description": "Paid via checking"
      }
    ]
  }
  ```

### `POST /journal-entries/{id}/post`
Atomically posts a draft journal entry. Validates double-entry balancing and account postability.

### `POST /journal-entries/{id}/reverse`
Generates an immutable posted reversal journal entry with swapped debits and credits.

---

## 4. General Ledger Endpoints (`/ledger`)

### `GET /ledger/accounts/{account_id}`
Returns chronological ledger transactions, opening balance, running balances, and closing balance.
- **Query Parameters**: `start_date` (YYYY-MM-DD), `end_date` (YYYY-MM-DD).

### `GET /ledger/summary`
Returns summary balances for all postable accounts.

---

## 5. Core Reporting Endpoints (`/reports`)

### `GET /reports/trial-balance`
Generates an unadjusted Trial Balance report.
- **Query Parameters**:
  - `as_of_date` (date, default: today)
  - `include_zero_balances` (boolean, default: false)

### `GET /reports/income-statement`
Generates Income Statement (P&L) for a specified date range.
- **Query Parameters**:
  - `start_date` (date, default: fiscal year start)
  - `end_date` (date, default: today)

### `GET /reports/balance-sheet`
Generates Statement of Financial Position as of date.
- **Query Parameters**:
  - `as_of_date` (date, default: today)

---

## 6. Financial Analysis Endpoints (`/analysis`)

### `GET /analysis/ratios`
Computes 13 financial ratios across Liquidity, Profitability, Solvency, and Efficiency categories.

### `GET /analysis/summary`
Executive overview containing live KPIs, rule-based health indicators, ratio snapshot, and period comparison.

### `GET /analysis/trends`
Monthly historical trend points for performance charts (Revenue, Expenses, Net Income, Assets, Liabilities, Equity).
- **Query Parameters**: `months` (int, default: 6).

### `GET /analysis/comparison`
Period-over-period comparative financial statement.
- **Query Parameters**: `current_start`, `current_end`, `previous_start`, `previous_end`.

---

## 7. Document Export Endpoints (`/exports`)

All export endpoints return HTTP `200 OK` with binary file streams and `Content-Disposition: attachment; filename="..."`.

| Endpoint | Output Format | MIME Type |
| :--- | :--- | :--- |
| `GET /exports/trial-balance/pdf` | Vector PDF | `application/pdf` |
| `GET /exports/trial-balance/excel` | Formatted Spreadsheet | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` |
| `GET /exports/income-statement/pdf` | Vector PDF | `application/pdf` |
| `GET /exports/income-statement/excel` | Formatted Spreadsheet | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` |
| `GET /exports/balance-sheet/pdf` | Vector PDF | `application/pdf` |
| `GET /exports/balance-sheet/excel` | Formatted Spreadsheet | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` |
| `GET /exports/ratios/pdf` | Vector PDF | `application/pdf` |
| `GET /exports/ratios/excel` | Formatted Spreadsheet | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` |

