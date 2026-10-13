import pytest
from fastapi.testclient import TestClient
from app.models.company import Company

def test_get_current_company(client: TestClient, test_company: Company):
    """Test retrieving current company settings."""
    response = client.get(
        "/api/v1/companies/current",
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test FinSight Corp"
    assert data["currency"] == "USD"
    assert data["id"] == str(test_company.id)

def test_update_company_settings(client: TestClient, test_company: Company):
    """Test updating company configuration."""
    update_data = {
        "name": "Acme Global SaaS Corp",
        "currency": "CAD",
        "fiscal_year_start_month": 7,
    }
    response = client.put(
        "/api/v1/companies/current",
        json=update_data,
        headers={"X-Company-Id": str(test_company.id)}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Acme Global SaaS Corp"
    assert data["currency"] == "CAD"
    assert data["fiscal_year_start_month"] == 7

