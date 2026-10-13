import uuid
import pytest
from fastapi.testclient import TestClient
from app.models.company import Company
from app.models.account import Account, AccountType

def test_account_creation_success(client: TestClient, test_company: Company):
    """Test standard valid account creation."""
    payload = {
        "code": "1050",
        "name": "Inventory - Raw Materials",
        "type": "ASSET",
        "parent_id": None,
        "is_active": True,
        "is_postable": True,
        "description": "Stock of raw components awaiting assembly",
    }
    response = client.post(
        "/api/v1/accounts",
        json=payload,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["code"] == "1050"
    assert data["name"] == "Inventory - Raw Materials"
    assert data["type"] == "ASSET"
    assert data["is_active"] is True
    assert data["is_postable"] is True
    assert data["company_id"] == str(test_company.id)
    assert "id" in data

def test_duplicate_account_code_rejection(client: TestClient, test_company: Company):
    """Test duplicate account code within same company is rejected with 409 Conflict."""
    payload = {
        "code": "1010",
        "name": "First Cash Account",
        "type": "ASSET",
    }
    r1 = client.post(
        "/api/v1/accounts",
        json=payload,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r1.status_code == 201

    duplicate_payload = {
        "code": "1010",
        "name": "Duplicate Cash Account",
        "type": "ASSET",
    }
    r2 = client.post(
        "/api/v1/accounts",
        json=duplicate_payload,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r2.status_code == 409
    assert "already exists" in r2.json()["detail"]

def test_duplicate_code_allowed_across_different_companies(
    client: TestClient, test_company: Company, second_company: Company
):
    """Test that two different companies CAN have the exact same account code."""
    payload = {
        "code": "1000",
        "name": "Assets Header",
        "type": "ASSET",
        "is_postable": False,
    }
    r1 = client.post(
        "/api/v1/accounts",
        json=payload,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r1.status_code == 201

    r2 = client.post(
        "/api/v1/accounts",
        json=payload,
        headers={"X-Company-Id": str(second_company.id)}
    )
    assert r2.status_code == 201
    assert r1.json()["id"] != r2.json()["id"]

def test_invalid_account_types_rejection(client: TestClient, test_company: Company):
    """Test that non-existent or invalid account types are rejected with 422."""
    invalid_payload = {
        "code": "9999",
        "name": "Crypto Futures Speculation",
        "type": "SPECULATIVE_ASSET",  # Invalid type
    }
    response = client.post(
        "/api/v1/accounts",
        json=invalid_payload,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert response.status_code == 422
    assert "Invalid account type" in str(response.json())

def test_parent_account_ownership_enforcement(
    client: TestClient, test_company: Company, second_company: Company
):
    """Test that assigning a parent account from another company is rejected."""
    # Create parent in second_company
    r_parent = client.post(
        "/api/v1/accounts",
        json={
            "code": "1000",
            "name": "Parent in Company B",
            "type": "ASSET",
            "is_postable": False,
        },
        headers={"X-Company-Id": str(second_company.id)}
    )
    assert r_parent.status_code == 201
    parent_id = r_parent.json()["id"]

    # Try to create child in test_company with parent_id from second_company
    r_child = client.post(
        "/api/v1/accounts",
        json={
            "code": "1010",
            "name": "Child in Company A",
            "type": "ASSET",
            "parent_id": parent_id,
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_child.status_code == 400
    assert "Parent account does not exist or does not belong to this company" in r_child.json()["detail"]

def test_inactive_parent_handling(client: TestClient, test_company: Company):
    """Test that creating an active account under an inactive parent is rejected."""
    # Create inactive parent
    r_parent = client.post(
        "/api/v1/accounts",
        json={
            "code": "2000",
            "name": "Inactive Liabilities",
            "type": "LIABILITY",
            "is_active": False,
            "is_postable": False,
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_parent.status_code == 201
    parent_id = r_parent.json()["id"]

    # Try to create active child under inactive parent
    r_child = client.post(
        "/api/v1/accounts",
        json={
            "code": "2010",
            "name": "Active Accounts Payable",
            "type": "LIABILITY",
            "parent_id": parent_id,
            "is_active": True,
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_child.status_code == 400
    assert "Cannot create an active account under inactive parent" in r_child.json()["detail"]

def test_deactivating_parent_with_active_children_rejected(client: TestClient, test_company: Company):
    """Test that deactivating a parent while active children exist is rejected."""
    # Create active parent
    r_parent = client.post(
        "/api/v1/accounts",
        json={
            "code": "3000",
            "name": "Active Equity Header",
            "type": "EQUITY",
            "is_active": True,
            "is_postable": False,
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_parent.status_code == 201
    parent_id = r_parent.json()["id"]

    # Create active child
    r_child = client.post(
        "/api/v1/accounts",
        json={
            "code": "3010",
            "name": "Common Stock",
            "type": "EQUITY",
            "parent_id": parent_id,
            "is_active": True,
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_child.status_code == 201

    # Attempt to deactivate parent
    r_update = client.put(
        f"/api/v1/accounts/{parent_id}",
        json={"is_active": False},
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_update.status_code == 400
    assert "active child accounts" in r_update.json()["detail"]

def test_account_update_success(client: TestClient, test_company: Company):
    """Test updating account attributes."""
    r_create = client.post(
        "/api/v1/accounts",
        json={
            "code": "4010",
            "name": "Original Revenue Name",
            "type": "REVENUE",
            "description": "Initial description",
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    account_id = r_create.json()["id"]

    r_update = client.put(
        f"/api/v1/accounts/{account_id}",
        json={
            "name": "Enterprise SaaS Revenue",
            "description": "Updated description for enterprise ARR",
            "is_postable": True,
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_update.status_code == 200
    updated = r_update.json()
    assert updated["name"] == "Enterprise SaaS Revenue"
    assert updated["description"] == "Updated description for enterprise ARR"

def test_circular_reference_prevention(client: TestClient, test_company: Company):
    """Test that an account cannot be its own parent."""
    r_create = client.post(
        "/api/v1/accounts",
        json={
            "code": "5010",
            "name": "Cloud Hosting",
            "type": "EXPENSE",
        },
        headers={"X-Company-Id": str(test_company.id)}
    )
    account_id = r_create.json()["id"]

    # Update with self as parent
    r_update = client.put(
        f"/api/v1/accounts/{account_id}",
        json={"parent_id": account_id},
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_update.status_code == 400
    assert "cannot be its own parent" in r_update.json()["detail"]

def test_account_search_and_filtering(client: TestClient, test_company: Company):
    """Test search query and account type filtering."""
    client.post(
        "/api/v1/accounts",
        json={"code": "1020", "name": "Checking Account Chase", "type": "ASSET"},
        headers={"X-Company-Id": str(test_company.id)}
    )
    client.post(
        "/api/v1/accounts",
        json={"code": "2010", "name": "Accounts Payable Vendors", "type": "LIABILITY"},
        headers={"X-Company-Id": str(test_company.id)}
    )

    # Filter by ASSET
    r_asset = client.get(
        "/api/v1/accounts?type=ASSET",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_asset.status_code == 200
    for acct in r_asset.json():
        assert acct["type"] == "ASSET"

    # Search by keyword
    r_search = client.get(
        "/api/v1/accounts?search=Chase",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_search.status_code == 200
    assert len(r_search.json()) == 1
    assert r_search.json()[0]["code"] == "1020"

def test_account_delete_protection(client: TestClient, test_company: Company):
    """Test that account with child accounts cannot be deleted."""
    r_parent = client.post(
        "/api/v1/accounts",
        json={"code": "6000", "name": "Operating Expenses", "type": "EXPENSE", "is_postable": False},
        headers={"X-Company-Id": str(test_company.id)}
    )
    parent_id = r_parent.json()["id"]

    r_child = client.post(
        "/api/v1/accounts",
        json={"code": "6010", "name": "Salaries & Wages", "type": "EXPENSE", "parent_id": parent_id},
        headers={"X-Company-Id": str(test_company.id)}
    )
    child_id = r_child.json()["id"]

    # Attempt to delete parent
    r_del_parent = client.delete(
        f"/api/v1/accounts/{parent_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_del_parent.status_code == 409
    assert "child account" in r_del_parent.json()["detail"]

    # Child can be deleted
    r_del_child = client.delete(
        f"/api/v1/accounts/{child_id}",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert r_del_child.status_code == 204

