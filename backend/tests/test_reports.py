import uuid
from decimal import Decimal
from datetime import date
import pytest
from fastapi.testclient import TestClient
from app.models.company import Company


# ==============================================================================
# Helper Functions for Test Setup
# ==============================================================================

def create_account(client: TestClient, company_id: uuid.UUID, code: str, name: str, acct_type: str, is_postable: bool = True, parent_id: str = None) -> str:
    payload = {
        "code": code,
        "name": name,
        "type": acct_type,
        "is_postable": is_postable,
    }
    if parent_id:
        payload["parent_id"] = parent_id
    r = client.post("/api/v1/accounts", json=payload, headers={"X-Company-Id": str(company_id)})
    assert r.status_code == 201, f"Failed to create account {code}: {r.text}"
    return r.json()["id"]


def post_journal(client: TestClient, company_id: uuid.UUID, entry_date: str, description: str, lines: list) -> dict:
    r = client.post(
        "/api/v1/journal-entries",
        json={
            "date": entry_date,
            "description": description,
            "auto_post": True,
            "lines": lines,
        },
        headers={"X-Company-Id": str(company_id)},
    )
    assert r.status_code == 201, f"Failed to post journal entry: {r.text}"
    return r.json()


# ==============================================================================
# 1. TRIAL BALANCE TESTS
# ==============================================================================

def test_trial_balance_balanced(client: TestClient, test_company: Company):
    """Test that balanced journal entries produce an exact balanced trial balance."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")

    post_journal(
        client, test_company.id, "2026-10-15", "Customer payment",
        [
            {"account_id": cash_id, "debit": "1000.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "1000.0000"},
        ]
    )

    r = client.get("/api/v1/reports/trial-balance", headers={"X-Company-Id": str(test_company.id)})
    assert r.status_code == 200
    data = r.json()
    assert data["is_balanced"] is True
    assert Decimal(str(data["difference"])) == Decimal("0.0000")
    assert Decimal(str(data["total_debits"])) == Decimal("1000.0000")
    assert Decimal(str(data["total_credits"])) == Decimal("1000.0000")


def test_trial_balance_excludes_draft(client: TestClient, test_company: Company):
    """Test that DRAFT transactions are excluded from Trial Balance."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")

    # Create unposted draft
    client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-15",
            "description": "Draft unposted sale",
            "auto_post": False,
            "lines": [
                {"account_id": cash_id, "debit": "500.0000", "credit": "0.0000"},
                {"account_id": rev_id, "debit": "0.0000", "credit": "500.0000"},
            ],
        },
        headers={"X-Company-Id": str(test_company.id)},
    )

    r = client.get("/api/v1/reports/trial-balance", headers={"X-Company-Id": str(test_company.id)})
    assert r.status_code == 200
    data = r.json()
    assert len(data["accounts"]) == 0
    assert Decimal(str(data["total_debits"])) == Decimal("0.0000")


def test_trial_balance_includes_posted_reversal(client: TestClient, test_company: Company):
    """Test that posted reversals properly adjust Trial Balance accounts."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")

    entry = post_journal(
        client, test_company.id, "2026-10-15", "Initial Sale",
        [
            {"account_id": cash_id, "debit": "2000.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "2000.0000"},
        ]
    )

    # Reverse entry
    r_rev = client.post(
        f"/api/v1/journal-entries/{entry['id']}/reverse",
        json={"description": "Reversal of initial sale"},
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r_rev.status_code == 201

    r = client.get("/api/v1/reports/trial-balance", headers={"X-Company-Id": str(test_company.id)})
    assert r.status_code == 200
    data = r.json()
    # Net balances should be 0, so without include_zero_balances it should be empty
    assert len(data["accounts"]) == 0
    assert Decimal(str(data["total_debits"])) == Decimal("0.0000")
    assert Decimal(str(data["total_credits"])) == Decimal("0.0000")
    assert data["is_balanced"] is True


def test_trial_balance_zero_balances_toggle(client: TestClient, test_company: Company):
    """Test include_zero_balances toggle returns accounts with zero balances when requested."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")
    exp_id = create_account(client, test_company.id, "6010", "Salaries", "EXPENSE")

    post_journal(
        client, test_company.id, "2026-10-15", "Sale",
        [
            {"account_id": cash_id, "debit": "100.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "100.0000"},
        ]
    )

    # Without include_zero_balances: exp_id (0 balance) excluded
    r1 = client.get("/api/v1/reports/trial-balance?include_zero_balances=false", headers={"X-Company-Id": str(test_company.id)})
    assert len(r1.json()["accounts"]) == 2

    # With include_zero_balances: exp_id included
    r2 = client.get("/api/v1/reports/trial-balance?include_zero_balances=true", headers={"X-Company-Id": str(test_company.id)})
    assert len(r2.json()["accounts"]) == 3
    account_codes = [a["account_code"] for a in r2.json()["accounts"]]
    assert "6010" in account_codes


def test_trial_balance_unusual_side_balance(client: TestClient, test_company: Company):
    """Test that an asset with net credit appears in credit column without sign inversion."""
    cash_id = create_account(client, test_company.id, "1010", "Bank Overdraft", "ASSET")
    ap_id = create_account(client, test_company.id, "2010", "AP", "LIABILITY")

    # Pay AP more than cash on hand (overdraft)
    post_journal(
        client, test_company.id, "2026-10-15", "Overdraft payment",
        [
            {"account_id": ap_id, "debit": "500.0000", "credit": "0.0000"},
            {"account_id": cash_id, "debit": "0.0000", "credit": "500.0000"},
        ]
    )

    r = client.get("/api/v1/reports/trial-balance", headers={"X-Company-Id": str(test_company.id)})
    assert r.status_code == 200
    data = r.json()
    cash_item = next(a for a in data["accounts"] if a["account_code"] == "1010")
    # Asset has net credit: must be in credit column as positive 500, debit is 0
    assert Decimal(str(cash_item["debit_balance"])) == Decimal("0.0000")
    assert Decimal(str(cash_item["credit_balance"])) == Decimal("500.0000")
    assert data["is_balanced"] is True


def test_trial_balance_date_filtering(client: TestClient, test_company: Company):
    """Test that transactions after as_of_date are excluded."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")

    post_journal(
        client, test_company.id, "2026-05-01", "Early Sale",
        [
            {"account_id": cash_id, "debit": "300.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "300.0000"},
        ]
    )
    post_journal(
        client, test_company.id, "2026-08-01", "Later Sale",
        [
            {"account_id": cash_id, "debit": "700.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "700.0000"},
        ]
    )

    # As of 2026-06-01: should only have 300
    r = client.get("/api/v1/reports/trial-balance?as_of_date=2026-06-01", headers={"X-Company-Id": str(test_company.id)})
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["total_debits"])) == Decimal("300.0000")


def test_trial_balance_company_isolation(client: TestClient, test_company: Company, second_company: Company):
    """Test that journal entries in company A do not leak into company B's trial balance."""
    cash_a = create_account(client, test_company.id, "1010", "Cash A", "ASSET")
    rev_a = create_account(client, test_company.id, "4010", "Rev A", "REVENUE")
    post_journal(
        client, test_company.id, "2026-10-15", "Sale A",
        [
            {"account_id": cash_a, "debit": "999.0000", "credit": "0.0000"},
            {"account_id": rev_a, "debit": "0.0000", "credit": "999.0000"},
        ]
    )

    r_b = client.get("/api/v1/reports/trial-balance", headers={"X-Company-Id": str(second_company.id)})
    assert r_b.status_code == 200
    data_b = r_b.json()
    assert len(data_b["accounts"]) == 0
    assert Decimal(str(data_b["total_debits"])) == Decimal("0.0000")


# ==============================================================================
# 2. INCOME STATEMENT TESTS
# ==============================================================================

def test_income_statement_revenue_and_expense_recognition(client: TestClient, test_company: Company):
    """Test accurate P&L revenue and expense calculations."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "SaaS Revenue", "REVENUE")
    exp_id = create_account(client, test_company.id, "6010", "Salaries", "EXPENSE")

    # Revenue: $10,000
    post_journal(
        client, test_company.id, "2026-10-10", "SaaS Subscriptions",
        [
            {"account_id": cash_id, "debit": "10000.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "10000.0000"},
        ]
    )
    # Expense: $3,000
    post_journal(
        client, test_company.id, "2026-10-12", "Salary Expense",
        [
            {"account_id": exp_id, "debit": "3000.0000", "credit": "0.0000"},
            {"account_id": cash_id, "debit": "0.0000", "credit": "3000.0000"},
        ]
    )

    r = client.get(
        "/api/v1/reports/income-statement?start_date=2026-10-01&end_date=2026-10-31",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["total_revenue"])) == Decimal("10000.0000")
    assert Decimal(str(data["total_expenses"])) == Decimal("3000.0000")
    assert Decimal(str(data["net_income"])) == Decimal("7000.0000")
    assert data["is_profit"] is True


def test_income_statement_net_loss(client: TestClient, test_company: Company):
    """Test net loss calculation when expenses exceed revenues."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")
    exp_id = create_account(client, test_company.id, "6010", "Office Rent", "EXPENSE")

    post_journal(
        client, test_company.id, "2026-10-10", "Small sale",
        [
            {"account_id": cash_id, "debit": "500.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "500.0000"},
        ]
    )
    post_journal(
        client, test_company.id, "2026-10-12", "Large Rent",
        [
            {"account_id": exp_id, "debit": "2000.0000", "credit": "0.0000"},
            {"account_id": cash_id, "debit": "0.0000", "credit": "2000.0000"},
        ]
    )

    r = client.get(
        "/api/v1/reports/income-statement?start_date=2026-10-01&end_date=2026-10-31",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["net_income"])) == Decimal("-1500.0000")
    assert data["is_profit"] is False


def test_income_statement_cogs_and_gross_profit(client: TestClient, test_company: Company):
    """Test COGS breakdown and Gross Profit calculation."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")
    cogs_id = create_account(client, test_company.id, "5010", "Cloud Hosting", "EXPENSE")
    opex_id = create_account(client, test_company.id, "6010", "Marketing", "EXPENSE")

    post_journal(
        client, test_company.id, "2026-10-10", "Revenue",
        [
            {"account_id": cash_id, "debit": "10000.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "10000.0000"},
        ]
    )
    post_journal(
        client, test_company.id, "2026-10-11", "Hosting (COGS)",
        [
            {"account_id": cogs_id, "debit": "2000.0000", "credit": "0.0000"},
            {"account_id": cash_id, "debit": "0.0000", "credit": "2000.0000"},
        ]
    )
    post_journal(
        client, test_company.id, "2026-10-12", "Marketing (OPEX)",
        [
            {"account_id": opex_id, "debit": "3000.0000", "credit": "0.0000"},
            {"account_id": cash_id, "debit": "0.0000", "credit": "3000.0000"},
        ]
    )

    r = client.get(
        "/api/v1/reports/income-statement?start_date=2026-10-01&end_date=2026-10-31",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["total_revenue"])) == Decimal("10000.0000")
    assert Decimal(str(data["gross_profit"])) == Decimal("8000.0000")
    assert Decimal(str(data["operating_income"])) == Decimal("5000.0000")
    assert Decimal(str(data["net_income"])) == Decimal("5000.0000")


def test_income_statement_invalid_date_range(client: TestClient, test_company: Company):
    """Test start_date > end_date returns 400 Bad Request."""
    r = client.get(
        "/api/v1/reports/income-statement?start_date=2026-12-31&end_date=2026-01-01",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 400
    assert "cannot be after" in r.json()["detail"]


# ==============================================================================
# 3. BALANCE SHEET TESTS
# ==============================================================================

def test_balance_sheet_accounting_equation_balanced(client: TestClient, test_company: Company):
    """
    Test that Assets = Liabilities + Equity holds exactly:
    Includes Common Stock investment, cash sale, and unpaid vendor bill.
    """
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    equipment_id = create_account(client, test_company.id, "1510", "Equipment", "ASSET")
    ap_id = create_account(client, test_company.id, "2010", "Accounts Payable", "LIABILITY")
    stock_id = create_account(client, test_company.id, "3010", "Common Stock", "EQUITY")
    rev_id = create_account(client, test_company.id, "4010", "Software Revenue", "REVENUE")
    exp_id = create_account(client, test_company.id, "6010", "Server Expense", "EXPENSE")

    # 1. Owner invests $50,000 cash for Common Stock
    post_journal(
        client, test_company.id, "2026-01-10", "Initial Equity Funding",
        [
            {"account_id": cash_id, "debit": "50000.0000", "credit": "0.0000"},
            {"account_id": stock_id, "debit": "0.0000", "credit": "50000.0000"},
        ]
    )

    # 2. Buy $15,000 equipment on credit (Accounts Payable)
    post_journal(
        client, test_company.id, "2026-01-15", "Equipment Purchase",
        [
            {"account_id": equipment_id, "debit": "15000.0000", "credit": "0.0000"},
            {"account_id": ap_id, "debit": "0.0000", "credit": "15000.0000"},
        ]
    )

    # 3. Earn $12,000 revenue in cash
    post_journal(
        client, test_company.id, "2026-02-01", "Client Revenue",
        [
            {"account_id": cash_id, "debit": "12000.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "12000.0000"},
        ]
    )

    # 4. Incur $4,000 server expense paid in cash
    post_journal(
        client, test_company.id, "2026-02-10", "Server Hosting",
        [
            {"account_id": exp_id, "debit": "4000.0000", "credit": "0.0000"},
            {"account_id": cash_id, "debit": "0.0000", "credit": "4000.0000"},
        ]
    )

    # Assets:
    # Cash = 50,000 + 12,000 - 4,000 = 58,000
    # Equipment = 15,000
    # Total Assets = 73,000

    # Liabilities:
    # Accounts Payable = 15,000

    # Equity:
    # Common Stock = 50,000
    # Current Period Earnings = 12,000 - 4,000 = 8,000
    # Total Equity = 58,000

    # Total Liabilities + Equity = 15,000 + 58,000 = 73,000!

    r = client.get(
        "/api/v1/reports/balance-sheet?as_of_date=2026-02-28",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["total_assets"])) == Decimal("73000.0000")
    assert Decimal(str(data["total_liabilities"])) == Decimal("15000.0000")
    assert Decimal(str(data["current_period_earnings"])) == Decimal("8000.0000")
    assert Decimal(str(data["total_equity"])) == Decimal("58000.0000")
    assert Decimal(str(data["total_liabilities_and_equity"])) == Decimal("73000.0000")
    assert Decimal(str(data["difference"])) == Decimal("0.0000")
    assert data["is_balanced"] is True


def test_balance_sheet_contra_asset_depreciation(client: TestClient, test_company: Company):
    """Test that contra-asset accounts (like Accumulated Depreciation) reduce total assets."""
    equip_id = create_account(client, test_company.id, "1510", "Computer Equipment", "ASSET")
    accum_depr_id = create_account(client, test_company.id, "1520", "Accumulated Depreciation", "ASSET")
    depr_exp_id = create_account(client, test_company.id, "6080", "Depreciation Expense", "EXPENSE")
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    stock_id = create_account(client, test_company.id, "3010", "Common Stock", "EQUITY")

    # Capitalize $10,000 equipment
    post_journal(
        client, test_company.id, "2026-01-01", "Funding and Equipment",
        [
            {"account_id": equip_id, "debit": "10000.0000", "credit": "0.0000"},
            {"account_id": stock_id, "debit": "0.0000", "credit": "10000.0000"},
        ]
    )

    # Post depreciation of $2,000: Debit Depreciation Expense, Credit Accumulated Depreciation
    post_journal(
        client, test_company.id, "2026-01-31", "January Depreciation",
        [
            {"account_id": depr_exp_id, "debit": "2000.0000", "credit": "0.0000"},
            {"account_id": accum_depr_id, "debit": "0.0000", "credit": "2000.0000"},
        ]
    )

    r = client.get(
        "/api/v1/reports/balance-sheet?as_of_date=2026-01-31",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    # Equipment net = 10,000 - 2,000 = 8,000 Total Assets
    assert Decimal(str(data["total_assets"])) == Decimal("8000.0000")
    # Current period earnings = -2,000 (net loss from depreciation)
    assert Decimal(str(data["current_period_earnings"])) == Decimal("-2000.0000")
    # Total equity = 10,000 - 2,000 = 8,000
    assert Decimal(str(data["total_equity"])) == Decimal("8000.0000")
    assert Decimal(str(data["total_liabilities_and_equity"])) == Decimal("8000.0000")
    assert data["is_balanced"] is True


def test_balance_sheet_multi_fiscal_year_split(client: TestClient, test_company: Company):
    """
    Test prior fiscal year unclosed earnings vs current fiscal year earnings.
    Fiscal year start month is 1 (January).
    """
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    stock_id = create_account(client, test_company.id, "3010", "Common Stock", "EQUITY")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")

    # Initial equity funding in 2025
    post_journal(
        client, test_company.id, "2025-06-01", "2025 Stock",
        [
            {"account_id": cash_id, "debit": "5000.0000", "credit": "0.0000"},
            {"account_id": stock_id, "debit": "0.0000", "credit": "5000.0000"},
        ]
    )

    # 2025 Prior year revenue: $3,000
    post_journal(
        client, test_company.id, "2025-11-15", "2025 Revenue",
        [
            {"account_id": cash_id, "debit": "3000.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "3000.0000"},
        ]
    )

    # 2026 Current year revenue: $4,000
    post_journal(
        client, test_company.id, "2026-03-20", "2026 Revenue",
        [
            {"account_id": cash_id, "debit": "4000.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "4000.0000"},
        ]
    )

    r = client.get(
        "/api/v1/reports/balance-sheet?as_of_date=2026-04-01",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["total_assets"])) == Decimal("12000.0000")
    assert Decimal(str(data["prior_unclosed_earnings"])) == Decimal("3000.0000")
    assert Decimal(str(data["current_period_earnings"])) == Decimal("4000.0000")
    assert Decimal(str(data["total_retained_earnings"])) == Decimal("7000.0000")
    assert Decimal(str(data["total_equity"])) == Decimal("12000.0000")
    assert data["is_balanced"] is True


# ==============================================================================
# 4. INTEGRATION & REALTIME UPDATES
# ==============================================================================

def test_posting_and_reversal_realtime_updates(client: TestClient, test_company: Company):
    """Test that posting a draft and then reversing it immediately updates TB, IS, and BS."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")

    # 1. Create draft
    r_draft = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-15",
            "description": "Pending sale",
            "auto_post": False,
            "lines": [
                {"account_id": cash_id, "debit": "4500.0000", "credit": "0.0000"},
                {"account_id": rev_id, "debit": "0.0000", "credit": "4500.0000"},
            ],
        },
        headers={"X-Company-Id": str(test_company.id)},
    )
    entry_id = r_draft.json()["id"]

    # Verify reports are 0 before posting
    assert client.get("/api/v1/reports/trial-balance", headers={"X-Company-Id": str(test_company.id)}).json()["total_debits"] == "0.0000"
    assert client.get("/api/v1/reports/income-statement", headers={"X-Company-Id": str(test_company.id)}).json()["total_revenue"] == "0.0000"
    assert client.get("/api/v1/reports/balance-sheet", headers={"X-Company-Id": str(test_company.id)}).json()["total_assets"] == "0.0000"

    # 2. Post entry
    r_post = client.post(f"/api/v1/journal-entries/{entry_id}/post", headers={"X-Company-Id": str(test_company.id)})
    assert r_post.status_code == 200

    # Verify reports reflect posted entry
    assert client.get("/api/v1/reports/trial-balance", headers={"X-Company-Id": str(test_company.id)}).json()["total_debits"] == "4500.0000"
    assert client.get("/api/v1/reports/income-statement", headers={"X-Company-Id": str(test_company.id)}).json()["total_revenue"] == "4500.0000"
    assert client.get("/api/v1/reports/balance-sheet", headers={"X-Company-Id": str(test_company.id)}).json()["total_assets"] == "4500.0000"

    # 3. Reverse entry
    r_rev = client.post(f"/api/v1/journal-entries/{entry_id}/reverse", headers={"X-Company-Id": str(test_company.id)})
    assert r_rev.status_code == 201

    # Verify reports reflect reversal
    assert client.get("/api/v1/reports/trial-balance", headers={"X-Company-Id": str(test_company.id)}).json()["total_debits"] == "0.0000"
    assert client.get("/api/v1/reports/income-statement", headers={"X-Company-Id": str(test_company.id)}).json()["total_revenue"] == "0.0000"
    assert client.get("/api/v1/reports/balance-sheet", headers={"X-Company-Id": str(test_company.id)}).json()["total_assets"] == "0.0000"


def test_income_statement_contra_revenue_sales_returns(client: TestClient, test_company: Company):
    """Test that debiting revenue (e.g. Sales Returns & Allowances) correctly reduces total revenue."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")

    # Initial sale $5,000
    post_journal(
        client, test_company.id, "2026-10-01", "Sale",
        [
            {"account_id": cash_id, "debit": "5000.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "5000.0000"},
        ]
    )

    # Customer return $1,000: Debit Revenue $1,000, Credit Cash $1,000
    post_journal(
        client, test_company.id, "2026-10-05", "Customer Return",
        [
            {"account_id": rev_id, "debit": "1000.0000", "credit": "0.0000"},
            {"account_id": cash_id, "debit": "0.0000", "credit": "1000.0000"},
        ]
    )

    r = client.get(
        "/api/v1/reports/income-statement?start_date=2026-10-01&end_date=2026-10-31",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    # Net revenue must be $4,000
    assert Decimal(str(data["total_revenue"])) == Decimal("4000.0000")
    assert Decimal(str(data["net_income"])) == Decimal("4000.0000")


def test_income_statement_multi_line_transaction(client: TestClient, test_company: Company):
    """Test multi-line split transaction affecting both COGS and operating expenses."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    cogs_id = create_account(client, test_company.id, "5010", "Cloud Hosting", "EXPENSE")
    opex_id = create_account(client, test_company.id, "6010", "Office Supplies", "EXPENSE")
    rev_id = create_account(client, test_company.id, "4010", "Consulting Rev", "REVENUE")

    # Multi-line entry: $10,000 Cash, $3,000 Hosting, $2,000 Supplies, $15,000 Total Rev
    post_journal(
        client, test_company.id, "2026-10-05", "Split Bill and Sale",
        [
            {"account_id": cash_id, "debit": "10000.0000", "credit": "0.0000"},
            {"account_id": cogs_id, "debit": "3000.0000", "credit": "0.0000"},
            {"account_id": opex_id, "debit": "2000.0000", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "15000.0000"},
        ]
    )

    r = client.get(
        "/api/v1/reports/income-statement?start_date=2026-10-01&end_date=2026-10-31",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["total_revenue"])) == Decimal("15000.0000")
    assert Decimal(str(data["gross_profit"])) == Decimal("12000.0000")
    assert Decimal(str(data["total_expenses"])) == Decimal("5000.0000")
    assert Decimal(str(data["net_income"])) == Decimal("10000.0000")


def test_income_statement_empty_period(client: TestClient, test_company: Company):
    """Test that a date range with zero activity cleanly returns zeros and profit=True."""
    r = client.get(
        "/api/v1/reports/income-statement?start_date=2020-01-01&end_date=2020-01-31",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["total_revenue"])) == Decimal("0.0000")
    assert Decimal(str(data["total_expenses"])) == Decimal("0.0000")
    assert Decimal(str(data["net_income"])) == Decimal("0.0000")
    assert data["is_profit"] is True


def test_balance_sheet_parent_child_hierarchy_no_double_count(client: TestClient, test_company: Company):
    """Test that parent header accounts with postable child accounts do not double-count balances."""
    # Create parent header 1000 Current Assets (non-postable)
    parent_id = create_account(client, test_company.id, "1000", "Current Assets Header", "ASSET", is_postable=False)
    # Create child accounts under 1000
    cash1_id = create_account(client, test_company.id, "1010", "Checking", "ASSET", is_postable=True, parent_id=parent_id)
    cash2_id = create_account(client, test_company.id, "1020", "Savings", "ASSET", is_postable=True, parent_id=parent_id)
    equity_id = create_account(client, test_company.id, "3010", "Capital", "EQUITY")

    post_journal(
        client, test_company.id, "2026-10-01", "Seed Capital",
        [
            {"account_id": cash1_id, "debit": "6000.0000", "credit": "0.0000"},
            {"account_id": cash2_id, "debit": "4000.0000", "credit": "0.0000"},
            {"account_id": equity_id, "debit": "0.0000", "credit": "10000.0000"},
        ]
    )

    r = client.get(
        "/api/v1/reports/balance-sheet?as_of_date=2026-10-31",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    # Total assets should be exactly 10,000 (6,000 + 4,000), NOT 20,000!
    assert Decimal(str(data["total_assets"])) == Decimal("10000.0000")
    assert Decimal(str(data["total_equity"])) == Decimal("10000.0000")
    assert data["is_balanced"] is True


def test_trial_balance_high_precision_monetary_accuracy(client: TestClient, test_company: Company):
    """Test 4-decimal place fractional precision without floating-point errors."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    rev_id = create_account(client, test_company.id, "4010", "Revenue", "REVENUE")

    post_journal(
        client, test_company.id, "2026-10-01", "Micro-transactions",
        [
            {"account_id": cash_id, "debit": "1234.5678", "credit": "0.0000"},
            {"account_id": rev_id, "debit": "0.0000", "credit": "1234.5678"},
        ]
    )

    r = client.get("/api/v1/reports/trial-balance", headers={"X-Company-Id": str(test_company.id)})
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["total_debits"])) == Decimal("1234.5678")
    assert Decimal(str(data["total_credits"])) == Decimal("1234.5678")
    assert Decimal(str(data["difference"])) == Decimal("0.0000")
    assert data["is_balanced"] is True


def test_balance_sheet_future_transactions_omitted(client: TestClient, test_company: Company):
    """Test that transactions posted with dates after as_of_date are excluded from Balance Sheet."""
    cash_id = create_account(client, test_company.id, "1010", "Cash", "ASSET")
    equity_id = create_account(client, test_company.id, "3010", "Equity", "EQUITY")

    # Transaction on 2026-01-15
    post_journal(
        client, test_company.id, "2026-01-15", "Jan Entry",
        [
            {"account_id": cash_id, "debit": "1000.0000", "credit": "0.0000"},
            {"account_id": equity_id, "debit": "0.0000", "credit": "1000.0000"},
        ]
    )
    # Transaction on 2026-03-15
    post_journal(
        client, test_company.id, "2026-03-15", "Mar Entry",
        [
            {"account_id": cash_id, "debit": "2000.0000", "credit": "0.0000"},
            {"account_id": equity_id, "debit": "0.0000", "credit": "2000.0000"},
        ]
    )

    # Balance Sheet as of 2026-01-31 should only have 1,000
    r = client.get(
        "/api/v1/reports/balance-sheet?as_of_date=2026-01-31",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert r.status_code == 200
    data = r.json()
    assert Decimal(str(data["total_assets"])) == Decimal("1000.0000")
    assert Decimal(str(data["total_equity"])) == Decimal("1000.0000")
    assert data["is_balanced"] is True

