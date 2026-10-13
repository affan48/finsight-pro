import uuid
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from app.models.company import Company

def test_draft_entries_omitted_from_general_ledger(client: TestClient, test_company: Company):
    """Test that DRAFT journal entries are strictly omitted from the General Ledger."""
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    rev_id = r_rev.json()["id"]

    # 1. Create a DRAFT journal entry (NOT posted)
    client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Unposted draft sale",
            "auto_post": False,
            "lines": [
                {"account_id": cash_id, "debit": "5000.0000", "credit": "0.0000"},
                {"account_id": rev_id, "debit": "0.0000", "credit": "5000.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )

    # 2. Check General Ledger for Cash -> Must have 0 transactions and $0.00 balance!
    r_ledger = client.get(
        f"/api/v1/ledger/accounts/{cash_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_ledger.status_code == 200
    report = r_ledger.json()
    assert report["transaction_count"] == 0
    assert len(report["transactions"]) == 0
    assert Decimal(str(report["closing_balance"])) == Decimal("0.0000")

def test_ledger_running_balances_and_closing_balance(client: TestClient, test_company: Company):
    """Test multi-transaction ledger calculation with exact running balances."""
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    rev_id = r_rev.json()["id"]

    r_rent = client.post(
        "/api/v1/accounts",
        json={"code": "6060", "name": "Rent Expense", "type": "EXPENSE"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    rent_id = r_rent.json()["id"]

    # Tx 1: Customer payment received: Debit Cash 10,000, Credit Revenue 10,000 (Oct 1)
    client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-01",
            "description": "Invoice #101 Payment",
            "auto_post": True,
            "lines": [
                {"account_id": cash_id, "debit": "10000.0000", "credit": "0.0000"},
                {"account_id": rev_id, "debit": "0.0000", "credit": "10000.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )

    # Tx 2: Office rent paid: Debit Rent 3,000, Credit Cash 3,000 (Oct 5)
    client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-05",
            "description": "October Office Rent",
            "auto_post": True,
            "lines": [
                {"account_id": rent_id, "debit": "3000.0000", "credit": "0.0000"},
                {"account_id": cash_id, "debit": "0.0000", "credit": "3000.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )

    # Tx 3: Second customer payment: Debit Cash 4,500, Credit Revenue 4,500 (Oct 10)
    client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-10",
            "description": "Invoice #102 Payment",
            "auto_post": True,
            "lines": [
                {"account_id": cash_id, "debit": "4500.0000", "credit": "0.0000"},
                {"account_id": rev_id, "debit": "0.0000", "credit": "4500.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )

    # Query Cash Ledger
    r_ledger = client.get(
        f"/api/v1/ledger/accounts/{cash_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_ledger.status_code == 200
    report = r_ledger.json()
    assert report["transaction_count"] == 3

    # Check Running Balances:
    # Row 1: +10,000 -> Running = 10,000 Dr
    # Row 2: -3,000  -> Running = 7,000 Dr
    # Row 3: +4,500  -> Running = 11,500 Dr
    txs = report["transactions"]
    assert Decimal(str(txs[0]["running_balance"])) == Decimal("10000.0000")
    assert txs[0]["running_balance_type"] == "Dr"

    assert Decimal(str(txs[1]["running_balance"])) == Decimal("7000.0000")
    assert txs[1]["running_balance_type"] == "Dr"

    assert Decimal(str(txs[2]["running_balance"])) == Decimal("11500.0000")
    assert txs[2]["running_balance_type"] == "Dr"

    # Summary checks
    assert Decimal(str(report["total_debits"])) == Decimal("14500.0000")
    assert Decimal(str(report["total_credits"])) == Decimal("3000.0000")
    assert Decimal(str(report["net_change"])) == Decimal("11500.0000")
    assert Decimal(str(report["closing_balance"])) == Decimal("11500.0000")
    assert report["closing_balance_type"] == "Dr"

def test_opening_balance_with_date_range_filter(client: TestClient, test_company: Company):
    """Test that start_date correctly computes opening balance from prior posted transactions."""
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    rev_id = r_rev.json()["id"]

    # Month 1 (September): Initial investment of 50,000 (posted Sept 15)
    client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-09-15",
            "description": "Initial Seed Capital",
            "auto_post": True,
            "lines": [
                {"account_id": cash_id, "debit": "50000.0000", "credit": "0.0000"},
                {"account_id": rev_id, "debit": "0.0000", "credit": "50000.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )

    # Month 2 (October): Transaction of 5,000 (posted Oct 10)
    client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-10",
            "description": "October sales",
            "auto_post": True,
            "lines": [
                {"account_id": cash_id, "debit": "5000.0000", "credit": "0.0000"},
                {"account_id": rev_id, "debit": "0.0000", "credit": "5000.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )

    # Query for October only: start_date=2026-10-01, end_date=2026-10-31
    r_oct = client.get(
        f"/api/v1/ledger/accounts/{cash_id}?start_date=2026-10-01&end_date=2026-10-31",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_oct.status_code == 200
    oct_report = r_oct.json()

    # Opening balance must be 50,000 Dr!
    assert Decimal(str(oct_report["opening_balance"])) == Decimal("50000.0000")
    assert oct_report["opening_balance_type"] == "Dr"

    # Only 1 transaction in October
    assert oct_report["transaction_count"] == 1
    assert Decimal(str(oct_report["total_debits"])) == Decimal("5000.0000")

    # Closing balance must be 55,000 Dr!
    assert Decimal(str(oct_report["closing_balance"])) == Decimal("55000.0000")
    assert oct_report["closing_balance_type"] == "Dr"

