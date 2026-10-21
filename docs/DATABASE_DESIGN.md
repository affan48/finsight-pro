# FinSight Pro — Database Design & Schema Specification

---

## 1. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    COMPANIES ||--o{ ACCOUNTS : "defines"
    COMPANIES ||--o{ JOURNAL_ENTRIES : "owns"
    ACCOUNTS ||--o{ ACCOUNTS : "parent of"
    ACCOUNTS ||--o{ JOURNAL_LINES : "referenced by"
    JOURNAL_ENTRIES ||--|{ JOURNAL_LINES : "contains"
    JOURNAL_ENTRIES ||--o| JOURNAL_ENTRIES : "reverses"

    COMPANIES {
        uuid id PK
        string name
        string legal_name
        string currency
        int fiscal_year_start_month
        string tax_id
        string timezone
        timestamp created_at
        timestamp updated_at
    }

    ACCOUNTS {
        uuid id PK
        uuid company_id FK
        string code
        string name
        string type
        uuid parent_id FK
        boolean is_active
        boolean is_postable
        string description
        timestamp created_at
        timestamp updated_at
    }

    JOURNAL_ENTRIES {
        uuid id PK
        uuid company_id FK
        string entry_number
        date date
        text description
        string reference
        string status
        timestamp posted_at
        string posted_by
        uuid reversal_of_id FK
        uuid reversed_by_id FK
        timestamp created_at
        timestamp updated_at
    }

    JOURNAL_LINES {
        uuid id PK
        uuid journal_entry_id FK
        uuid account_id FK
        numeric debit
        numeric credit
        text description
        int line_number
        timestamp created_at
        timestamp updated_at
    }
```

---

## 2. Table Schemas & Data Dictionaries

### 2.1 Table: `companies`
Stores corporate entity configurations. Supports multi-entity scoping.

| Column | Type | Nullable | Default | Constraints & Description |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `UUID` | No | `gen_random_uuid()` | Primary Key |
| `name` | `VARCHAR(255)` | No | — | Commercial trading name |
| `legal_name` | `VARCHAR(255)` | Yes | `NULL` | Registered legal entity name |
| `currency` | `VARCHAR(3)` | No | `'USD'` | ISO 4217 3-letter currency code |
| `fiscal_year_start_month` | `INTEGER` | No | `1` | `CHECK (1 <= month <= 12)` |
| `tax_id` | `VARCHAR(50)` | Yes | `NULL` | Federal/corporate tax identifier |
| `timezone` | `VARCHAR(50)` | No | `'UTC'` | Operating timezone |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | No | `now()` | Audit creation timestamp |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | No | `now()` | Audit update timestamp |

### 2.2 Table: `accounts`
Represents the hierarchical Chart of Accounts (COA) adhering to GAAP categories.

| Column | Type | Nullable | Default | Constraints & Description |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `UUID` | No | `gen_random_uuid()` | Primary Key |
| `company_id` | `UUID` | No | — | Foreign Key $\to$ `companies.id` ON DELETE CASCADE |
| `code` | `VARCHAR(50)` | No | — | Unique account code per company |
| `name` | `VARCHAR(255)` | No | — | Account title |
| `type` | `VARCHAR(20)` | No | — | Enum: `ASSET`, `LIABILITY`, `EQUITY`, `REVENUE`, `EXPENSE` |
| `parent_id` | `UUID` | Yes | `NULL` | Self-referential FK $\to$ `accounts.id` ON DELETE SET NULL |
| `is_active` | `BOOLEAN` | No | `TRUE` | Soft-deletion and deactivation flag |
| `is_postable` | `BOOLEAN` | No | `TRUE` | `TRUE` = detail leaf; `FALSE` = header group |
| `description` | `TEXT` | Yes | `NULL` | Accounting narrative |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | No | `now()` | Audit timestamp |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | No | `now()` | Audit timestamp |

**Indexes & Constraints**:
- `uq_accounts_company_code`: `UNIQUE (company_id, code)`
- `idx_accounts_company_type`: Index on `(company_id, type)`
- `idx_accounts_parent_id`: Index on `parent_id`

### 2.3 Table: `journal_entries`
Header table for accounting transactions enforcing immutability and audit tracking.

| Column | Type | Nullable | Default | Constraints & Description |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `UUID` | No | `gen_random_uuid()` | Primary Key |
| `company_id` | `UUID` | No | — | Foreign Key $\to$ `companies.id` ON DELETE CASCADE |
| `entry_number` | `VARCHAR(50)` | No | — | Unique human-readable code (e.g. `JE-2026-0001`) |
| `date` | `DATE` | No | — | Effective accounting transaction date |
| `description` | `TEXT` | No | — | Business purpose or memorandum |
| `reference` | `VARCHAR(100)` | Yes | `NULL` | Source document reference (Invoice, Bill, Check) |
| `status` | `VARCHAR(20)` | No | `'DRAFT'` | Enum: `DRAFT`, `POSTED`, `VOID` |
| `posted_at` | `TIMESTAMP WITH TIME ZONE` | Yes | `NULL` | Immutability lock timestamp |
| `posted_by` | `VARCHAR(100)` | Yes | `NULL` | Auditor / user identifier |
| `reversal_of_id` | `UUID` | Yes | `NULL` | FK $\to$ `journal_entries.id` (entry being reversed) |
| `reversed_by_id` | `UUID` | Yes | `NULL` | FK $\to$ `journal_entries.id` (entry that reversed this) |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | No | `now()` | Audit timestamp |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | No | `now()` | Audit timestamp |

**Indexes & Constraints**:
- `uq_journal_entries_company_entry_number`: `UNIQUE (company_id, entry_number)`
- `idx_journal_entries_company_date`: Index on `(company_id, date)`
- `idx_journal_entries_status`: Index on `(status)`

### 2.4 Table: `journal_lines`
Individual debits and credits that make up a double-entry transaction.

| Column | Type | Nullable | Default | Constraints & Description |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `UUID` | No | `gen_random_uuid()` | Primary Key |
| `journal_entry_id` | `UUID` | No | — | FK $\to$ `journal_entries.id` ON DELETE CASCADE |
| `account_id` | `UUID` | No | — | FK $\to$ `accounts.id` ON DELETE RESTRICT |
| `debit` | `NUMERIC(18,4)` | No | `0.0000` | Debit amount; $\ge 0$ |
| `credit` | `NUMERIC(18,4)` | No | `0.0000` | Credit amount; $\ge 0$ |
| `description` | `TEXT` | Yes | `NULL` | Line-specific memo |
| `line_number` | `INTEGER` | No | `1` | Ordering index within transaction |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | No | `now()` | Audit timestamp |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | No | `now()` | Audit timestamp |

**Check Constraints**:
- `chk_journal_lines_debit_non_negative`: `debit >= 0`
- `chk_journal_lines_credit_non_negative`: `credit >= 0`
- `chk_journal_lines_not_both_zero`: `NOT (debit = 0 AND credit = 0)`
- `chk_journal_lines_mutually_exclusive`: `NOT (debit > 0 AND credit > 0)`

---

## 3. Database Indexes for Query Optimization

1. **`journal_lines(account_id, journal_entry_id)`**: Speeds up General Ledger running balance calculation by allowing direct index scans across all lines for a specific account.
2. **`journal_entries(company_id, status, date)`**: Essential for reporting services (Trial Balance, P&L, Balance Sheet) to filter only `POSTED` transactions within date intervals without full-table scans.
3. **`accounts(company_id, is_active, is_postable)`**: Used by Chart of Accounts search and journal line validation dropdowns.

