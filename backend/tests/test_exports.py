import io
import pytest
from datetime import date
from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
import openpyxl

from app.models.company import Company
from app.models.account import Account, AccountType
from app.models.journal import JournalEntry, JournalLine, JournalEntryStatus
from app.services.export_service import sanitize_excel_cell


@pytest.fixture
def export_accounts(db_session: Session, test_company: Company):
    accounts = {
        "cash": Account(company_id=test_company.id, code="1010", name="Checking Account", type=AccountType.ASSET, is_postable=True),
        "eq": Account(company_id=test_company.id, code="3010", name="Founder Capital", type=AccountType.EQUITY, is_postable=True),
        "rev": Account(company_id=test_company.id, code="4010", name="Consulting Income", type=AccountType.REVENUE, is_postable=True),
        "exp": Account(company_id=test_company.id, code="6010", name="Office Supplies", type=AccountType.EXPENSE, is_postable=True),
    }
    for a in accounts.values():
        db_session.add(a)
    db_session.commit()
    for a in accounts.values():
        db_session.refresh(a)

    # Post a simple balanced transaction
    entry = JournalEntry(
        company_id=test_company.id,
        entry_number="JRN-EXP-001",
        date=date.today(),
        description="Initial funding and revenue",
        status=JournalEntryStatus.POSTED,
    )
    db_session.add(entry)
    db_session.flush()

    db_session.add(JournalLine(journal_entry_id=entry.id, account_id=accounts["cash"].id, debit=Decimal("15000.00"), credit=Decimal("0"), line_number=1))
    db_session.add(JournalLine(journal_entry_id=entry.id, account_id=accounts["eq"].id, debit=Decimal("0"), credit=Decimal("10000.00"), line_number=2))
    db_session.add(JournalLine(journal_entry_id=entry.id, account_id=accounts["rev"].id, debit=Decimal("0"), credit=Decimal("5000.00"), line_number=3))
    db_session.commit()

    return accounts


def test_sanitize_excel_cell_formula_injection():
    """Verify formula injection characters are safely escaped with leading single quote."""
    assert sanitize_excel_cell("=1+1") == "'=1+1"
    assert sanitize_excel_cell("+SUM(A1:A10)") == "'+SUM(A1:A10)"
    assert sanitize_excel_cell("-10+20") == "'-10+20"
    assert sanitize_excel_cell("@cmd|' /C calc'!A0") == "'@cmd|' /C calc'!A0"
    assert sanitize_excel_cell("\tTab") == "'\tTab"
    assert sanitize_excel_cell("\rReturn") == "'\rReturn"
    # Normal safe strings and numbers should remain untouched
    assert sanitize_excel_cell("Normal Text") == "Normal Text"
    assert sanitize_excel_cell(12345) == 12345
    assert sanitize_excel_cell(Decimal("99.99")) == Decimal("99.99")


def test_trial_balance_pdf_export(client: TestClient, test_company: Company, export_accounts: dict):
    response = client.get(
        "/api/v1/exports/trial-balance/pdf",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/pdf"
    assert "attachment; filename=" in response.headers["Content-Disposition"]
    assert response.content.startswith(b"%PDF")
    assert len(response.content) > 1000


def test_trial_balance_excel_export(client: TestClient, test_company: Company, export_accounts: dict):
    response = client.get(
        "/api/v1/exports/trial-balance/excel",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    assert "openxmlformats" in response.headers["Content-Type"]
    assert "attachment; filename=" in response.headers["Content-Disposition"]
    # Verify openpyxl can load the exported bytes without corruption
    wb = openpyxl.load_workbook(io.BytesIO(response.content))
    sheet = wb.active
    assert sheet is not None
    assert sheet.title == "Trial Balance"
    wb.close()


def test_income_statement_pdf_export(client: TestClient, test_company: Company, export_accounts: dict):
    response = client.get(
        "/api/v1/exports/income-statement/pdf",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


def test_income_statement_excel_export(client: TestClient, test_company: Company, export_accounts: dict):
    response = client.get(
        "/api/v1/exports/income-statement/excel",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    wb = openpyxl.load_workbook(io.BytesIO(response.content))
    sheet = wb.active
    assert "Income Statement" in sheet.title or "Statement" in sheet.title
    wb.close()


def test_balance_sheet_pdf_export(client: TestClient, test_company: Company, export_accounts: dict):
    response = client.get(
        "/api/v1/exports/balance-sheet/pdf",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


def test_balance_sheet_excel_export(client: TestClient, test_company: Company, export_accounts: dict):
    response = client.get(
        "/api/v1/exports/balance-sheet/excel",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    wb = openpyxl.load_workbook(io.BytesIO(response.content))
    assert wb.active is not None
    wb.close()


def test_ratios_pdf_export(client: TestClient, test_company: Company, export_accounts: dict):
    response = client.get(
        "/api/v1/exports/ratios/pdf",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


def test_ratios_excel_export(client: TestClient, test_company: Company, export_accounts: dict):
    response = client.get(
        "/api/v1/exports/ratios/excel",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    wb = openpyxl.load_workbook(io.BytesIO(response.content))
    assert wb.active is not None
    wb.close()
