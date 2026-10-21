import uuid
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from app.models.company import Company

# ==============================================================================
# PHASE 2: DAY 1 FUNCTIONAL TEST CASES (AUDIT & REGRESSION)
# ==============================================================================

def test_tc06_multi_level_circular_hierarchy_prevention(client: TestClient, test_company: Company):
    """
    TC06: Prevent multi-level circular hierarchy:
    Parent A -> Child B -> Grandchild C.
    Attempting to set Parent A's parent_id = C must be rejected.
    """
    # 1. Create Account A (Root)
    r_a = client.post(
        "/api/v1/accounts",
        json={"code": "1000", "name": "Asset Root A", "type": "ASSET", "is_postable": False},
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_a.status_code == 201
    id_a = r_a.json()["id"]

    # 2. Create Account B with parent A
    r_b = client.post(
        "/api/v1/accounts",
        json={"code": "1100", "name": "Sub-Asset B", "type": "ASSET", "parent_id": id_a, "is_postable": False},
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_b.status_code == 201
    id_b = r_b.json()["id"]

    # 3. Create Account C with parent B
    r_c = client.post(
        "/api/v1/accounts",
        json={"code": "1110", "name": "Sub-Asset C", "type": "ASSET", "parent_id": id_b, "is_postable": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_c.status_code == 201
    id_c = r_c.json()["id"]

    # 4. Attempt to update Account A setting parent_id = C (creates cycle A -> B -> C -> A)
    r_cycle = client.put(
        f"/api/v1/accounts/{id_a}",
        json={"parent_id": id_c},
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_cycle.status_code == 400
    assert "circular" in r_cycle.json()["detail"].lower()


def test_tc10_prevent_deletion_of_referenced_account(client: TestClient, test_company: Company):
    """
    TC10: Prevent deletion of accounts referenced in journal lines.
    Must return 409 Conflict.
    """
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Operating Cash", "type": "ASSET", "is_postable": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Subscription ARR", "type": "REVENUE", "is_postable": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    rev_id = r_rev.json()["id"]

    # Create journal entry referencing cash and revenue
    r_entry = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Customer invoice",
            "auto_post": False,
            "lines": [
                {"account_id": cash_id, "debit": "500.0000", "credit": "0.0000"},
                {"account_id": rev_id, "debit": "0.0000", "credit": "500.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_entry.status_code == 201

    # Attempt to delete referenced cash account -> must fail with 409 Conflict
    r_del = client.delete(
        f"/api/v1/accounts/{cash_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_del.status_code == 409
    assert "journal transaction line" in r_del.json()["detail"].lower()


def test_tc13_active_inactive_filters(client: TestClient, test_company: Company):
    """
    TC13: Verify active / inactive filtering via GET /accounts?is_active=...
    """
    client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Active Cash", "type": "ASSET", "is_active": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    client.post(
        "/api/v1/accounts",
        json={"code": "1090", "name": "Old Closed Bank", "type": "ASSET", "is_active": False},
        headers={"X-Company-Id": str(test_company.id)}
    )

    r_active = client.get(
        "/api/v1/accounts?is_active=true",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_active.status_code == 200
    for a in r_active.json():
        assert a["is_active"] is True

    r_inactive = client.get(
        "/api/v1/accounts?is_active=false",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_inactive.status_code == 200
    assert len(r_inactive.json()) >= 1
    for a in r_inactive.json():
        assert a["is_active"] is False


def test_tc14_account_hierarchy_tree(client: TestClient, test_company: Company):
    """
    TC14: Verify account hierarchy tree returns nested children.
    """
    r_parent = client.post(
        "/api/v1/accounts",
        json={"code": "1000", "name": "Assets", "type": "ASSET", "is_postable": False},
        headers={"X-Company-Id": str(test_company.id)}
    )
    parent_id = r_parent.json()["id"]

    client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET", "parent_id": parent_id, "is_postable": True},
        headers={"X-Company-Id": str(test_company.id)}
    )

    r_tree = client.get(
        "/api/v1/accounts/tree",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_tree.status_code == 200
    tree = r_tree.json()
    assert len(tree) >= 1
    found_parent = next((n for n in tree if n["id"] == parent_id), None)
    assert found_parent is not None
    assert len(found_parent["children"]) == 1
    assert found_parent["children"][0]["code"] == "1010"


def test_tc15_idempotent_account_seeding(client: TestClient, test_company: Company):
    """
    TC15: Verify idempotent standard account seeding.
    Calling /accounts/seed multiple times should return the count without crashing.
    """
    r1 = client.post(
        "/api/v1/accounts/seed",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r1.status_code == 200
    count1 = r1.json()["account_count"]

    r2 = client.post(
        "/api/v1/accounts/seed",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r2.status_code == 200
    count2 = r2.json()["account_count"]
    assert count1 == count2


def test_tc17_dashboard_metrics(client: TestClient, test_company: Company):
    """
    TC17: Verify dashboard account counts and category breakdown.
    """
    client.post(
        "/api/v1/accounts",
        json={"code": "1000", "name": "Current Assets", "type": "ASSET", "is_postable": False, "is_active": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash on Hand", "type": "ASSET", "is_postable": True, "is_active": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    client.post(
        "/api/v1/accounts",
        json={"code": "2010", "name": "Accounts Payable", "type": "LIABILITY", "is_postable": True, "is_active": False},
        headers={"X-Company-Id": str(test_company.id)}
    )

    r_dash = client.get(
        "/api/v1/dashboard/summary",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_dash.status_code == 200
    data = r_dash.json()
    assert data["total_accounts"] == 3
    assert data["active_accounts"] == 2
    assert data["inactive_accounts"] == 1
    assert data["postable_accounts"] == 2
    assert data["header_accounts"] == 1
    assert "ASSET" in data["type_breakdown"]
    assert data["type_breakdown"]["ASSET"]["count"] == 2


# ==============================================================================
# PHASE 3: DAY 2 JOURNAL TESTING & EDGE CASES
# ==============================================================================

def test_draft_journal_edit_and_delete(client: TestClient, test_company: Company):
    """
    Test editing and deleting a DRAFT journal entry.
    """
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )

    # 1. Create Draft
    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Original draft memo",
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "100.0000", "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "100.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 201
    entry_id = r_create.json()["id"]

    # 2. Update Draft
    r_update = client.put(
        f"/api/v1/journal-entries/{entry_id}",
        json={
            "description": "Updated draft memo",
            "reference": "REF-UPDATED-01",
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "250.0000", "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "250.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_update.status_code == 200
    assert r_update.json()["description"] == "Updated draft memo"
    assert Decimal(str(r_update.json()["total_debit"])) == Decimal("250.0000")

    # 3. Delete Draft
    r_del = client.delete(
        f"/api/v1/journal-entries/{entry_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_del.status_code == 204

    # 4. Verify 404
    r_check = client.get(
        f"/api/v1/journal-entries/{entry_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_check.status_code == 404


def test_journal_line_mutual_exclusivity(client: TestClient, test_company: Company):
    """
    Test that a single journal line cannot have both debit > 0 and credit > 0.
    Must be rejected with 422 Unprocessable Entity.
    """
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )

    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Both debit and credit on single line",
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "100.0000", "credit": "50.0000"}, # INVALID
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "50.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 422
    assert "both debit and credit" in str(r_create.json()).lower()


def test_negative_amounts_rejected(client: TestClient, test_company: Company):
    """
    Test that negative debit or credit amounts are rejected with 422.
    """
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )

    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Negative debit test",
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "-100.0000", "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "-100.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 422


def test_zero_amount_lines_rejected(client: TestClient, test_company: Company):
    """
    Test that zero debit and zero credit lines are rejected with 422.
    """
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )

    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Zero amount line",
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "0.0000", "credit": "0.0000"},
                {"account_id": r_cash.json()["id"], "debit": "0.0000", "credit": "0.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 422


def test_four_decimal_places_precision(client: TestClient, test_company: Company):
    """
    Test that 4 decimal places are preserved exactly in PostgreSQL NUMERIC(18, 4).
    """
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )

    precise_val = "1234.5678"
    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "High precision currency test",
            "auto_post": True,
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": precise_val, "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": precise_val},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 201
    entry = r_create.json()
    assert Decimal(str(entry["lines"][0]["debit"])) == Decimal("1234.5678")
    assert Decimal(str(entry["lines"][1]["credit"])) == Decimal("1234.5678")


def test_entry_number_sequencing(client: TestClient, test_company: Company):
    """
    Test sequential generation of entry numbers (JE-2026-0001, JE-2026-0002).
    """
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )

    r1 = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "First auto-number entry",
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "100.0000", "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "100.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r1.status_code == 201
    num1 = r1.json()["entry_number"]
    assert num1.startswith("JE-2026-")

    r2 = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Second auto-number entry",
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "200.0000", "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "200.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r2.status_code == 201
    num2 = r2.json()["entry_number"]
    assert num2 > num1


def test_reject_reversal_of_draft(client: TestClient, test_company: Company):
    """
    Test that attempting to reverse an unposted DRAFT entry is rejected with 400.
    """
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )

    r_draft = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Draft unposted sale",
            "auto_post": False,
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "100.0000", "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "100.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_draft.status_code == 201
    draft_id = r_draft.json()["id"]

    # Reversal attempt on DRAFT must fail with 400
    r_rev = client.post(
        f"/api/v1/journal-entries/{draft_id}/reverse",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_rev.status_code == 400
    assert "only posted journal entries can be reversed" in r_rev.json()["detail"].lower()


# ==============================================================================
# PHASE 4: GENERAL LEDGER ADVANCED CHECKS
# ==============================================================================

def test_credit_normal_account_ledger_display(client: TestClient, test_company: Company):
    """
    Verify that credit-normal accounts (e.g. Liability 2010 Accounts Payable)
    display Cr indicator when credits exceed debits.
    """
    r_ap = client.post(
        "/api/v1/accounts",
        json={"code": "2010", "name": "Accounts Payable", "type": "LIABILITY"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    ap_id = r_ap.json()["id"]

    r_exp = client.post(
        "/api/v1/accounts",
        json={"code": "5010", "name": "Hosting Expense", "type": "EXPENSE"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    exp_id = r_exp.json()["id"]

    # Post bill: Debit Expense 3500, Credit Accounts Payable 3500
    client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "AWS Hosting Bill Accrual",
            "auto_post": True,
            "lines": [
                {"account_id": exp_id, "debit": "3500.0000", "credit": "0.0000"},
                {"account_id": ap_id, "debit": "0.0000", "credit": "3500.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )

    r_ledger = client.get(
        f"/api/v1/ledger/accounts/{ap_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_ledger.status_code == 200
    report = r_ledger.json()
    assert report["normal_balance"] == "Credit"
    assert report["closing_balance_type"] == "Cr"
    assert "3,500.00 Cr" in report["closing_balance_formatted"]


def test_ledger_summary_reconciliation(client: TestClient, test_company: Company):
    """
    Verify that GET /ledger/summary matches individual GET /ledger/accounts/{id}.
    """
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Operating Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_stock = client.post(
        "/api/v1/accounts",
        json={"code": "3010", "name": "Common Stock", "type": "EQUITY"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    stock_id = r_stock.json()["id"]

    client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Capital contribution",
            "auto_post": True,
            "lines": [
                {"account_id": cash_id, "debit": "20000.0000", "credit": "0.0000"},
                {"account_id": stock_id, "debit": "0.0000", "credit": "20000.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )

    r_sum = client.get(
        "/api/v1/ledger/summary",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_sum.status_code == 200
    summary = r_sum.json()

    cash_sum = next((s for s in summary if s["account_id"] == cash_id), None)
    stock_sum = next((s for s in summary if s["account_id"] == stock_id), None)

    assert cash_sum is not None
    assert Decimal(str(cash_sum["total_debits"])) == Decimal("20000.0000")
    assert cash_sum["balance_type"] == "Dr"

    assert stock_sum is not None
    assert Decimal(str(stock_sum["total_credits"])) == Decimal("20000.0000")
    assert stock_sum["balance_type"] == "Cr"

