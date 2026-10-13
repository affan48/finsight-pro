import uuid
import pytest
from fastapi.testclient import TestClient
from app.models.company import Company

def test_balanced_draft_journal_entry_creation(client: TestClient, test_company: Company):
    """Test creating a multi-line balanced double-entry journal."""
    # Create two accounts
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1020", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4010", "name": "Subscription Revenue", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    rev_id = r_rev.json()["id"]

    entry_payload = {
        "entry_number": "JE-2026-0001",
        "date": "2026-10-13",
        "description": "Customer annual subscription payment",
        "reference": "INV-10023",
        "status": "DRAFT",
        "lines": [
            {
                "account_id": cash_id,
                "description": "Debit Cash for subscription collected",
                "debit": "12500.0000",
                "credit": "0.0000"
            },
            {
                "account_id": rev_id,
                "description": "Credit Revenue for annual plan",
                "debit": "0.0000",
                "credit": "12500.0000"
            }
        ]
    }

    response = client.post(
        "/api/v1/journal-entries",
        json=entry_payload,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["entry_number"] == "JE-2026-0001"
    assert data["status"] == "DRAFT"
    assert len(data["lines"]) == 2
    assert float(data["total_debit"]) == 12500.0
    assert float(data["total_credit"]) == 12500.0

def test_unbalanced_journal_entry_rejection(client: TestClient, test_company: Company):
    """Test that unbalanced double-entry journals are rejected."""
    r_cash = client.post(
        "/api/v1/accounts",
        json={"code": "1010", "name": "Cash", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    cash_id = r_cash.json()["id"]

    r_rev = client.post(
        "/api/v1/accounts",
        json={"code": "4020", "name": "Services", "type": "REVENUE"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    rev_id = r_rev.json()["id"]

    unbalanced_payload = {
        "entry_number": "JE-2026-0002",
        "date": "2026-10-13",
        "description": "Unbalanced journal test",
        "lines": [
            {
                "account_id": cash_id,
                "debit": "1000.0000",
                "credit": "0.0000"
            },
            {
                "account_id": rev_id,
                "debit": "0.0000",
                "credit": "950.0000"  # Off by 50!
            }
        ]
    }

    response = client.post(
        "/api/v1/journal-entries",
        json=unbalanced_payload,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert response.status_code == 422
    assert "unbalanced" in str(response.json())

