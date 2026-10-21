import uuid
from datetime import date, timedelta
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.account import Account, AccountType
from app.models.journal import JournalEntry, JournalLine, JournalEntryStatus
from app.services import financial_analysis_service, report_service


@pytest.fixture
def analysis_accounts(db_session: Session, test_company: Company):
    """Create a balanced standard Chart of Accounts for ratio and trend tests."""
    accounts = {
        "cash": Account(company_id=test_company.id, code="1010", name="Cash & Cash Equivalents", type=AccountType.ASSET, is_postable=True),
        "ar": Account(company_id=test_company.id, code="1020", name="Accounts Receivable", type=AccountType.ASSET, is_postable=True),
        "inv": Account(company_id=test_company.id, code="1030", name="Merchandise Inventory", type=AccountType.ASSET, is_postable=True),
        "equip": Account(company_id=test_company.id, code="1510", name="Equipment & Machines", type=AccountType.ASSET, is_postable=True),
        "ap": Account(company_id=test_company.id, code="2010", name="Accounts Payable", type=AccountType.LIABILITY, is_postable=True),
        "loan": Account(company_id=test_company.id, code="2510", name="Long-Term Bank Loan", type=AccountType.LIABILITY, is_postable=True),
        "equity": Account(company_id=test_company.id, code="3010", name="Common Stock", type=AccountType.EQUITY, is_postable=True),
        "rev": Account(company_id=test_company.id, code="4010", name="Software Subscription Revenue", type=AccountType.REVENUE, is_postable=True),
        "cogs": Account(company_id=test_company.id, code="5010", name="Cost of Goods Sold", type=AccountType.EXPENSE, is_postable=True),
        "opex": Account(company_id=test_company.id, code="6010", name="General & Administrative", type=AccountType.EXPENSE, is_postable=True),
    }
    for acct in accounts.values():
        db_session.add(acct)
    db_session.commit()
    for acct in accounts.values():
        db_session.refresh(acct)
    return accounts


def _create_posted_entry(db: Session, company: Company, entry_date: date, lines: list, desc: str = "Test Entry"):
    entry = JournalEntry(
        company_id=company.id,
        entry_number=f"JRN-{uuid.uuid4().hex[:6].upper()}",
        date=entry_date,
        description=desc,
        status=JournalEntryStatus.POSTED,
    )
    db.add(entry)
    db.flush()

    for idx, (acct_id, debit, credit) in enumerate(lines, start=1):
        line = JournalLine(
            journal_entry_id=entry.id,
            account_id=acct_id,
            debit=Decimal(str(debit)),
            credit=Decimal(str(credit)),
            line_number=idx,
        )
        db.add(line)
    db.commit()
    db.refresh(entry)
    return entry


def test_financial_ratios_standard_calculation(client: TestClient, db_session: Session, test_company: Company, analysis_accounts: dict):
    """Verify that liquidity, profitability, solvency, and efficiency ratios calculate accurately."""
    today = date.today()

    # 1. Equity Contribution: Dr Cash 100k, Cr Equity 100k
    _create_posted_entry(db_session, test_company, today - timedelta(days=20), [
        (analysis_accounts["cash"].id, 100000, 0),
        (analysis_accounts["equity"].id, 0, 100000),
    ])

    # 2. Equipment purchase with Loan & Cash: Dr Equip 50k, Cr Cash 10k, Cr Loan 40k
    _create_posted_entry(db_session, test_company, today - timedelta(days=15), [
        (analysis_accounts["equip"].id, 50000, 0),
        (analysis_accounts["cash"].id, 0, 10000),
        (analysis_accounts["loan"].id, 0, 40000),
    ])

    # 3. Short term liability (AP): Dr Inventory 10k, Cr AP 10k
    _create_posted_entry(db_session, test_company, today - timedelta(days=10), [
        (analysis_accounts["inv"].id, 10000, 0),
        (analysis_accounts["ap"].id, 0, 10000),
    ])

    # 4. Revenue & AR: Dr AR 20k, Dr Cash 30k, Cr Rev 50k
    _create_posted_entry(db_session, test_company, today - timedelta(days=5), [
        (analysis_accounts["ar"].id, 20000, 0),
        (analysis_accounts["cash"].id, 30000, 0),
        (analysis_accounts["rev"].id, 0, 50000),
    ])

    # 5. Expenses: Dr COGS 15k, Dr OpEx 10k, Cr Cash 25k
    _create_posted_entry(db_session, test_company, today - timedelta(days=2), [
        (analysis_accounts["cogs"].id, 15000, 0),
        (analysis_accounts["opex"].id, 10000, 0),
        (analysis_accounts["cash"].id, 0, 25000),
    ])

    response = client.get(
        "/api/v1/analysis/ratios",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["company_id"] == str(test_company.id)
    assert len(data["categories"]) == 4

    # Extract all flat ratios
    flat = {r["id"]: r for cat in data["categories"] for r in cat["ratios"]}

    # Liquidity Checks:
    # Current Assets = Cash (100k - 10k + 30k - 25k = 95k) + AR (20k) + Inventory (10k) = 125,000
    # Current Liabilities = AP (10k)
    # Current Ratio = 125k / 10k = 12.50x
    cr = flat["current_ratio"]
    assert cr["status"] == "AVAILABLE"
    assert Decimal(str(cr["value"])) == Decimal("12.50")

    # Quick Ratio = (125k - 10k inventory) / 10k = 11.50x
    qr = flat["quick_ratio"]
    assert Decimal(str(qr["value"])) == Decimal("11.50")

    # Profitability Checks:
    # Revenue = 50k, COGS = 15k, OpEx = 10k -> Net Income = 25,000
    # Net Margin = (25k / 50k) * 100 = 50.00%
    nm = flat["net_profit_margin"]
    assert Decimal(str(nm["value"])) == Decimal("50.00")

    # Gross Margin = ((50k - 15k) / 50k) * 100 = 70.00%
    gm = flat["gross_profit_margin"]
    assert Decimal(str(gm["value"])) == Decimal("70.00")


def test_zero_denominator_safe_handling(client: TestClient, db_session: Session, test_company: Company, analysis_accounts: dict):
    """Verify safe division returns UNAVAILABLE with explanation when denominator is zero."""
    today = date.today()
    # Only Cash and Equity, no liabilities and no revenue
    _create_posted_entry(db_session, test_company, today, [
        (analysis_accounts["cash"].id, 50000, 0),
        (analysis_accounts["equity"].id, 0, 50000),
    ])

    response = client.get(
        "/api/v1/analysis/ratios",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    data = response.json()
    flat = {r["id"]: r for cat in data["categories"] for r in cat["ratios"]}

    # Current Liabilities is 0, Current Ratio should be UNAVAILABLE
    cr = flat["current_ratio"]
    assert cr["status"] == "UNAVAILABLE"
    assert cr["value"] is None
    assert "Current Liabilities are" in cr["explanation"]

    # Revenue is 0, Net Profit Margin should be UNAVAILABLE
    npm = flat["net_profit_margin"]
    assert npm["status"] == "UNAVAILABLE"
    assert npm["value"] is None


def test_negative_equity_warning_disclosure(client: TestClient, db_session: Session, test_company: Company, analysis_accounts: dict):
    """Verify that when cumulative losses make Equity negative, solvency ratios flag WARNING."""
    today = date.today()
    # Owner puts in 1,000 equity, company incurs 10,000 expense on credit (AP)
    _create_posted_entry(db_session, test_company, today - timedelta(days=5), [
        (analysis_accounts["cash"].id, 1000, 0),
        (analysis_accounts["equity"].id, 0, 1000),
    ])
    _create_posted_entry(db_session, test_company, today - timedelta(days=2), [
        (analysis_accounts["opex"].id, 10000, 0),
        (analysis_accounts["ap"].id, 0, 10000),
    ])

    response = client.get(
        "/api/v1/analysis/ratios",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    data = response.json()
    flat = {r["id"]: r for cat in data["categories"] for r in cat["ratios"]}

    de = flat["debt_to_equity"]
    # Total equity is 1k - 10k = -9,000
    assert de["status"] == "WARNING"
    assert "Negative Equity" in de["status_label"] or "negative" in de["explanation"].lower()


def test_rule_based_health_indicators(client: TestClient, db_session: Session, test_company: Company, analysis_accounts: dict):
    """Verify that rule-based health indicators report deterministic FAVORABLE/UNFAVORABLE statuses."""
    today = date.today()

    # Profitable scenario
    _create_posted_entry(db_session, test_company, today - timedelta(days=10), [
        (analysis_accounts["cash"].id, 100000, 0),
        (analysis_accounts["equity"].id, 0, 100000),
    ])
    _create_posted_entry(db_session, test_company, today - timedelta(days=5), [
        (analysis_accounts["cash"].id, 20000, 0),
        (analysis_accounts["rev"].id, 0, 20000),
    ])

    response = client.get(
        "/api/v1/analysis/summary",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    data = response.json()
    assert "kpis" in data
    assert "health_indicators" in data
    indicators = {ind["id"]: ind for ind in data["health_indicators"]}

    assert "net_profitability" in indicators
    assert indicators["net_profitability"]["status"] == "FAVORABLE"
    assert "Net Income > 0" in indicators["net_profitability"]["rule"]


def test_period_comparison_flows_and_snapshots(client: TestClient, db_session: Session, test_company: Company, analysis_accounts: dict):
    """Verify period comparison treats Income Statement as flows and Balance Sheet as snapshots."""
    today = date.today()
    last_month_start = date(today.year, today.month - 1, 1) if today.month > 1 else date(today.year - 1, 12, 1)
    last_month_end = date(today.year, today.month, 1) - timedelta(days=1)
    cur_month_start = date(today.year, today.month, 1)

    # Transaction in prior period: 10,000 revenue
    _create_posted_entry(db_session, test_company, last_month_start + timedelta(days=5), [
        (analysis_accounts["cash"].id, 10000, 0),
        (analysis_accounts["rev"].id, 0, 10000),
    ])

    # Transaction in current period: 25,000 revenue
    _create_posted_entry(db_session, test_company, cur_month_start + timedelta(days=1), [
        (analysis_accounts["cash"].id, 25000, 0),
        (analysis_accounts["rev"].id, 0, 25000),
    ])

    response = client.get(
        f"/api/v1/analysis/comparison?current_start={cur_month_start}&current_end={today}&previous_start={last_month_start}&previous_end={last_month_end}",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    data = response.json()
    items = {it["metric_id"]: it for it in data["items"]}

    # Revenue flow: cur = 25k, prev = 10k, change = +15k (+150%)
    rev = items["total_revenue"]
    assert Decimal(str(rev["current_value"])) == Decimal("25000.0000")
    assert Decimal(str(rev["previous_value"])) == Decimal("10000.0000")
    assert Decimal(str(rev["absolute_change"])) == Decimal("15000.0000")
    assert rev["trend"] == "UP"
    assert rev["is_favorable"] is True

    # Assets snapshot: prev ending cash = 10k, cur ending cash = 35k (cumulative)
    assets = items["total_assets"]
    assert Decimal(str(assets["previous_value"])) == Decimal("10000.0000")
    assert Decimal(str(assets["current_value"])) == Decimal("35000.0000")


def test_financial_trends_endpoint(client: TestClient, db_session: Session, test_company: Company):
    """Verify trends endpoint returns chronological monthly points."""
    response = client.get(
        "/api/v1/analysis/trends?months=6",
        headers={"X-Company-Id": str(test_company.id)},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["interval"] == "monthly"
    assert len(data["points"]) == 6
    for pt in data["points"]:
        assert "revenue" in pt
        assert "expenses" in pt
        assert "net_income" in pt
        assert "assets" in pt
        assert "liabilities" in pt
        assert "equity" in pt
