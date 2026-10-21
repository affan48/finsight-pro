from datetime import date
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.account import Account, AccountType
from app.models.journal import JournalEntry, JournalLine, JournalEntryStatus
from app.services import report_service, journal_service, financial_analysis_service


def test_accounting_golden_dataset_full_reconciliation(client: TestClient, db_session: Session, test_company: Company):
    """
    Executes the deterministic university accounting scenario specified in Section 10:
    1. Owner invests 100,000 cash.
    2. Equipment purchased for cash 20,000.
    3. Service revenue received 35,000.
    4. Rent paid 10,000.
    5. Salary paid 15,000.
    """
    today = date.today()

    # Create Accounts
    cash = Account(company_id=test_company.id, code="1010", name="Cash", type=AccountType.ASSET, is_postable=True)
    equip = Account(company_id=test_company.id, code="1510", name="Equipment", type=AccountType.ASSET, is_postable=True)
    capital = Account(company_id=test_company.id, code="3010", name="Owner Capital", type=AccountType.EQUITY, is_postable=True)
    revenue = Account(company_id=test_company.id, code="4010", name="Service Revenue", type=AccountType.REVENUE, is_postable=True)
    rent_exp = Account(company_id=test_company.id, code="6010", name="Rent Expense", type=AccountType.EXPENSE, is_postable=True)
    salary_exp = Account(company_id=test_company.id, code="6020", name="Salary Expense", type=AccountType.EXPENSE, is_postable=True)

    for a in [cash, equip, capital, revenue, rent_exp, salary_exp]:
        db_session.add(a)
    db_session.commit()

    def post_tx(desc: str, lines: list):
        entry = JournalEntry(
            company_id=test_company.id,
            entry_number=f"JRN-GOLDEN-{desc[:4].upper()}",
            date=today,
            description=desc,
            status=JournalEntryStatus.POSTED,
        )
        db_session.add(entry)
        db_session.flush()
        for idx, (acct, d, c) in enumerate(lines, 1):
            db_session.add(JournalLine(
                journal_entry_id=entry.id,
                account_id=acct.id,
                debit=Decimal(str(d)),
                credit=Decimal(str(c)),
                line_number=idx,
            ))
        db_session.commit()
        db_session.refresh(entry)
        return entry

    # 1. Owner invests 100,000 cash
    post_tx("Owner Capital Contribution", [(cash, 100000, 0), (capital, 0, 100000)])

    # 2. Equipment purchased for cash 20,000
    post_tx("Equipment Cash Purchase", [(equip, 20000, 0), (cash, 0, 20000)])

    # 3. Service revenue received 35,000
    post_tx("Service Revenue Received", [(cash, 35000, 0), (revenue, 0, 35000)])

    # 4. Rent paid 10,000
    post_tx("Office Rent Paid", [(rent_exp, 10000, 0), (cash, 0, 10000)])

    # 5. Salary paid 15,000
    salary_entry = post_tx("Staff Salary Paid", [(salary_exp, 15000, 0), (cash, 0, 15000)])

    # ==============================================================================
    # VERIFY TRIAL BALANCE
    # ==============================================================================
    tb = report_service.get_trial_balance(db_session, test_company, as_of_date=today)
    assert tb.is_balanced is True
    assert tb.difference == Decimal("0.0000")
    assert tb.total_debits == Decimal("135000.0000")
    assert tb.total_credits == Decimal("135000.0000")

    tb_map = {a.account_code: a for a in tb.accounts}
    assert tb_map["1010"].debit_balance == Decimal("90000.0000")
    assert tb_map["1510"].debit_balance == Decimal("20000.0000")
    assert tb_map["3010"].credit_balance == Decimal("100000.0000")
    assert tb_map["4010"].credit_balance == Decimal("35000.0000")
    assert tb_map["6010"].debit_balance == Decimal("10000.0000")
    assert tb_map["6020"].debit_balance == Decimal("15000.0000")

    # ==============================================================================
    # VERIFY INCOME STATEMENT
    # ==============================================================================
    start_date = report_service._get_fiscal_year_start(today, test_company.fiscal_year_start_month)
    pnl = report_service.get_income_statement(db_session, test_company, start_date=start_date, end_date=today)
    assert pnl.total_revenue == Decimal("35000.0000")
    assert pnl.total_expenses == Decimal("25000.0000")
    assert pnl.net_income == Decimal("10000.0000")
    assert pnl.is_profit is True

    # ==============================================================================
    # VERIFY BALANCE SHEET
    # ==============================================================================
    bs = report_service.get_balance_sheet(db_session, test_company, as_of_date=today)
    assert bs.total_assets == Decimal("110000.0000")
    assert bs.total_liabilities == Decimal("0.0000")
    assert bs.current_period_earnings == Decimal("10000.0000")
    assert bs.total_equity == Decimal("110000.0000")
    assert bs.total_liabilities_and_equity == Decimal("110000.0000")
    assert bs.difference == Decimal("0.0000")
    assert bs.is_balanced is True

    # ==============================================================================
    # REVERSAL TEST: Reverse salary payment of 15,000
    # ==============================================================================
    rev_entry = journal_service.reverse_journal_entry(
        db_session,
        test_company.id,
        salary_entry.id,
        reversal_date=today,
        reversal_description="Reversal of incorrect salary payment",
    )
    assert rev_entry.status == JournalEntryStatus.POSTED

    # Re-verify Income Statement: Expenses should drop from 25k to 10k, Net Income rises to 25k
    pnl_after = report_service.get_income_statement(db_session, test_company, start_date=start_date, end_date=today)
    assert pnl_after.total_revenue == Decimal("35000.0000")
    assert pnl_after.total_expenses == Decimal("10000.0000")
    assert pnl_after.net_income == Decimal("25000.0000")

    # Re-verify Balance Sheet: Cash should rise back to 105,000 (90k + 15k). Assets = 125,000 = Equity 125,000
    bs_after = report_service.get_balance_sheet(db_session, test_company, as_of_date=today)
    assert bs_after.total_assets == Decimal("125000.0000")
    assert bs_after.total_equity == Decimal("125000.0000")
    assert bs_after.is_balanced is True
    assert bs_after.difference == Decimal("0.0000")
