import uuid
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from app.models.company import Company

def test_balanced_journal_posting(client: TestClient, test_company: Company):
    """Test standard balanced multi-line journal entry draft and subsequent posting."""
    # 1. Create two active postable accounts
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET", "is_postable": True, "is_active": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "SaaS Revenue", "type": "REVENUE", "is_postable": True, "is_active": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    rev_id = r_rev.json()["id"]

    # 2. Create Draft Journal Entry
    entry_payload = {
        "date": "2026-10-14",
        "description": "Enterprise customer annual subscription",
        "reference": "INV-2026-001",
        "lines": [
            {"account_id": cash_id, "description": "Cash debit", "debit": "50000.0000", "credit": "0.0000", "line_number": 1},
            {"account_id": rev_id, "description": "Revenue credit", "debit": "0.0000", "credit": "50000.0000", "line_number": 2},
        ]
    }
    r_create = client.post(
        "/api/v1/journal-entries",
        json=entry_payload,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 201
    entry_data = r_create.json()
    assert entry_data["status"] == "DRAFT"
    entry_id = entry_data["id"]

    # 3. Post the Journal Entry
    r_post = client.post(
        f"/api/v1/journal-entries/{entry_id}/post",
        json={"posted_by": "Senior Accountant"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_post.status_code == 200
    posted_data = r_post.json()
    assert posted_data["status"] == "POSTED"
    assert posted_data["posted_by"] == "Senior Accountant"
    assert posted_data["posted_at"] is not None
    assert Decimal(str(posted_data["total_debit"])) == Decimal("50000.0000")
    assert Decimal(str(posted_data["total_credit"])) == Decimal("50000.0000")

def test_unbalanced_entry_rejection_at_posting(client: TestClient, test_company: Company):
    """Test that unbalanced debit/credit entries are rejected at posting time."""
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1020", "name": "Checking Account", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_ap = client.post(
        "/api/v1/accounts",
        json={"code": "2010", "name": "Accounts Payable", "type": "LIABILITY"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    ap_id = r_ap.json()["id"]

    # Create incomplete draft with single line
    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Incomplete draft entry",
            "lines": [
                {"account_id": cash_id, "debit": "1000.0000", "credit": "0.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 201
    entry_id = r_create.json()["id"]

    # Try to post incomplete draft -> must fail with 422 Unprocessable Entity
    r_post = client.post(
        f"/api/v1/journal-entries/{entry_id}/post",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_post.status_code == 422
    assert "at least two lines" in r_post.json()["detail"].lower()

def test_invalid_account_rejection(client: TestClient, test_company: Company):
    """Test rejection when journal line contains non-existent account ID."""
    fake_id = str(uuid.uuid4())
    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Ghost account test",
            "lines": [
                {"account_id": fake_id, "debit": "100.0000", "credit": "0.0000"},
                {"account_id": fake_id, "debit": "0.0000", "credit": "100.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 400
    assert "does not exist" in r_create.json()["detail"]

def test_inactive_account_rejection(client: TestClient, test_company: Company):
    """Test that posting to an inactive account is strictly rejected."""
    r_active = client.post(
        "/api/v1/accounts",
        json={"code": "1030", "name": "Active Checking", "type": "ASSET", "is_active": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    active_id = r_active.json()["id"]

    r_inactive = client.post(
        "/api/v1/accounts",
        json={"code": "1040", "name": "Decommissioned Bank", "type": "ASSET", "is_active": False},
        headers={"X-Company-Id": str(test_company.id)}
    )
    inactive_id = r_inactive.json()["id"]

    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Inactive bank transfer",
            "lines": [
                {"account_id": active_id, "debit": "200.0000", "credit": "0.0000"},
                {"account_id": inactive_id, "debit": "0.0000", "credit": "200.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    entry_id = r_create.json()["id"]

    r_post = client.post(
        f"/api/v1/journal-entries/{entry_id}/post",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_post.status_code == 422
    assert "inactive" in r_post.json()["detail"].lower()

def test_non_postable_account_rejection(client: TestClient, test_company: Company):
    """Test that posting to a summary header group account is strictly rejected."""
    r_header = client.post(
        "/api/v1/accounts",
        json={"code": "1000", "name": "Current Assets Summary", "type": "ASSET", "is_postable": False},
        headers={"X-Company-Id": str(test_company.id)}
    )
    header_id = r_header.json()["id"]

    r_child = client.post(
        "/api/v1/accounts",
        json={"code": "1015", "name": "Petty Cash", "type": "ASSET", "is_postable": True},
        headers={"X-Company-Id": str(test_company.id)}
    )
    child_id = r_child.json()["id"]

    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Header posting test",
            "lines": [
                {"account_id": header_id, "debit": "300.0000", "credit": "0.0000"},
                {"account_id": child_id, "debit": "0.0000", "credit": "300.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    entry_id = r_create.json()["id"]

    r_post = client.post(
        f"/api/v1/journal-entries/{entry_id}/post",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_post.status_code == 422
    assert "summary header group" in r_post.json()["detail"]

def test_cross_company_account_rejection(
    client: TestClient, test_company: Company, second_company: Company
):
    """Test that accounts from a different company cannot be included in a journal entry."""
    r_comp_a = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash Co A", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    account_a = r_comp_a.json()["id"]

    r_comp_b = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash Co B", "type": "ASSET"},
        headers={"X-Company-Id": str(second_company.id)}
    )
    account_b = r_comp_b.json()["id"]

    # Attempt to create in Company A using an account from Company B -> must fail with 400
    r_create = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Cross-company leak test",
            "lines": [
                {"account_id": account_a, "debit": "1000.0000", "credit": "0.0000"},
                {"account_id": account_b, "debit": "0.0000", "credit": "1000.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 400
    assert "does not belong to this company" in r_create.json()["detail"]

def test_duplicate_posting_prevention(client: TestClient, test_company: Company):
    """Test that posting an already posted journal entry is rejected with 409 Conflict."""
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
            "description": "Double post test",
            "auto_post": True,
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "1200.0000", "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "1200.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 201
    entry_id = r_create.json()["id"]
    assert r_create.json()["status"] == "POSTED"

    # Attempt to post again
    r_second_post = client.post(
        f"/api/v1/journal-entries/{entry_id}/post",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_second_post.status_code == 409
    assert "already POSTED" in r_second_post.json()["detail"]

def test_posted_journal_immutability(client: TestClient, test_company: Company):
    """Test that posted journal entries cannot be edited or deleted."""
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
            "description": "Immutable entry",
            "auto_post": True,
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "750.0000", "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "750.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    entry_id = r_create.json()["id"]

    # 1. Update attempt must be rejected
    r_update = client.put(
        f"/api/v1/journal-entries/{entry_id}",
        json={"description": "Tampered description"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_update.status_code == 409
    assert "immutable" in r_update.json()["detail"].lower()

    # 2. Delete attempt must be rejected
    r_delete = client.delete(
        f"/api/v1/journal-entries/{entry_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_delete.status_code == 409
    assert "immutable" in r_delete.json()["detail"].lower()

def test_reversal_entry_correctness(client: TestClient, test_company: Company):
    """Test that reversing a posted journal creates an atomic new entry with swapped lines."""
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_exp = client.post(
        "/api/v1/accounts",
        json={"code": "5010", "name": "Server Hosting", "type": "EXPENSE"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    exp_id = r_exp.json()["id"]

    # Post original entry: Debit Expense 2400, Credit Cash 2400
    r_orig = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Cloud hosting invoice AWS",
            "auto_post": True,
            "lines": [
                {"account_id": exp_id, "debit": "2400.0000", "credit": "0.0000"},
                {"account_id": cash_id, "debit": "0.0000", "credit": "2400.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    orig_entry = r_orig.json()
    orig_id = orig_entry["id"]

    # Execute Reversal
    r_reverse = client.post(
        f"/api/v1/journal-entries/{orig_id}/reverse",
        json={"description": "Correcting billing discrepancy on AWS"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_reverse.status_code == 201
    rev_data = r_reverse.json()
    assert rev_data["status"] == "POSTED"
    assert rev_data["reversal_of_id"] == orig_id

    # Verify lines are SWAPPED:
    # Original: Expense was debited 2400 -> In reversal: Expense is CREDITED 2400!
    # Original: Cash was credited 2400 -> In reversal: Cash is DEBITED 2400!
    for line in rev_data["lines"]:
        if line["account_id"] == exp_id:
            assert Decimal(str(line["credit"])) == Decimal("2400.0000")
            assert Decimal(str(line["debit"])) == Decimal("0.0000")
        elif line["account_id"] == cash_id:
            assert Decimal(str(line["debit"])) == Decimal("2400.0000")
            assert Decimal(str(line["credit"])) == Decimal("0.0000")

    # Check original entry now reflects reversed_by_id
    r_orig_check = client.get(
        f"/api/v1/journal-entries/{orig_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_orig_check.json()["is_reversed"] is True
    assert r_orig_check.json()["reversed_by_id"] == rev_data["id"]

def test_duplicate_reversal_prevention(client: TestClient, test_company: Company):
    """Test that an already reversed journal entry cannot be reversed again."""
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

    r_orig = client.post(
        "/api/v1/journal-entries",
        json={
            "date": "2026-10-14",
            "description": "Subscription entry to reverse",
            "auto_post": True,
            "lines": [
                {"account_id": r_cash.json()["id"], "debit": "100.0000", "credit": "0.0000"},
                {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "100.0000"},
            ]
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    orig_id = r_orig.json()["id"]

    # First reversal succeeds
    r_rev1 = client.post(
        f"/api/v1/journal-entries/{orig_id}/reverse",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_rev1.status_code == 201

    # Second reversal fails with 409
    r_rev2 = client.post(
        f"/api/v1/journal-entries/{orig_id}/reverse",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_rev2.status_code == 409
    assert "already been reversed" in r_rev2.json()["detail"]

def test_multi_line_split_journal_entry(client: TestClient, test_company: Company):
    """Test multi-line compound journal: e.g. Customer pays cash + discount for revenue."""
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    r_disc = client.post(
        "/api/v1/accounts",
        json={"code": "6030", "name": "Early Pay Discount", "type": "EXPENSE"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Gross Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )

    # Compound 3-line entry: Debit Cash 950, Debit Discount 50, Credit Revenue 1000
    compound_payload = {
        "date": "2026-10-14",
        "description": "Customer settlement with 5% discount",
        "auto_post": True,
        "lines": [
            {"account_id": r_cash.json()["id"], "debit": "950.0000", "credit": "0.0000", "line_number": 1},
            {"account_id": r_disc.json()["id"], "debit": "50.0000", "credit": "0.0000", "line_number": 2},
            {"account_id": r_rev.json()["id"], "debit": "0.0000", "credit": "1000.0000", "line_number": 3},
        ]
    }
    r_create = client.post(
        "/api/v1/journal-entries",
        json=compound_payload,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_create.status_code == 201
    data = r_create.json()
    assert data["status"] == "POSTED"
    assert len(data["lines"]) == 3
    assert Decimal(str(data["total_debit"])) == Decimal("1000.0000")
    assert Decimal(str(data["total_credit"])) == Decimal("1000.0000")
