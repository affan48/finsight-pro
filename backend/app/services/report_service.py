import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
from sqlalchemy import select, func, and_
from sqlalchemy.orm import Session
from app.models.account import Account, AccountType
from app.models.company import Company
from app.models.journal import JournalEntry, JournalLine, JournalEntryStatus
from app.schemas.reports import (
    TrialBalanceReport,
    TrialBalanceItem,
    IncomeStatementReport,
    IncomeStatementSection,
    IncomeStatementItem,
    BalanceSheetReport,
    BalanceSheetSection,
    BalanceSheetItem,
)


def _get_fiscal_year_start(as_of_date: date, fy_start_month: int) -> date:
    """Calculate the start date of the current fiscal year for the given as_of_date."""
    if as_of_date.month >= fy_start_month:
        return date(as_of_date.year, fy_start_month, 1)
    else:
        return date(as_of_date.year - 1, fy_start_month, 1)


def _get_normal_balance(acct_type: AccountType) -> str:
    """Returns 'Debit' for Asset and Expense; 'Credit' for Liability, Equity, Revenue."""
    if acct_type in (AccountType.ASSET, AccountType.EXPENSE):
        return "Debit"
    return "Credit"


def get_trial_balance(
    db: Session,
    company: Company,
    as_of_date: Optional[date] = None,
    include_zero_balances: bool = False,
) -> TrialBalanceReport:
    """
    Computes a date-specific unadjusted Trial Balance from POSTED journal lines.
    Enforces double-entry rules:
    Net Balance = Total Debits - Total Credits
    If Net > 0: Debit Balance
    If Net < 0: Credit Balance
    Total Debits must equal Total Credits.
    """
    if as_of_date is None:
        as_of_date = date.today()

    # 1. Fetch all accounts for this company to build parent lookups
    all_accounts = (
        db.execute(
            select(Account)
            .where(Account.company_id == company.id)
            .order_by(Account.code.asc())
        )
        .scalars()
        .all()
    )
    account_map: Dict[uuid.UUID, Account] = {a.id: a for a in all_accounts}

    # Only postable accounts have journal lines
    postable_accounts = [a for a in all_accounts if a.is_postable]

    # 2. Query aggregated posted debits and credits up to as_of_date
    stmt = (
        select(
            JournalLine.account_id,
            func.coalesce(func.sum(JournalLine.debit), Decimal("0.0000")).label("tot_debit"),
            func.coalesce(func.sum(JournalLine.credit), Decimal("0.0000")).label("tot_credit"),
        )
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
            JournalEntry.date <= as_of_date,
        )
        .group_by(JournalLine.account_id)
    )
    results = db.execute(stmt).all()
    balance_map: Dict[uuid.UUID, Tuple[Decimal, Decimal]] = {
        row.account_id: (Decimal(str(row.tot_debit)), Decimal(str(row.tot_credit)))
        for row in results
    }

    # 3. Build line items
    items: List[TrialBalanceItem] = []
    total_debits = Decimal("0.0000")
    total_credits = Decimal("0.0000")

    for acct in postable_accounts:
        tot_deb, tot_cred = balance_map.get(acct.id, (Decimal("0.0000"), Decimal("0.0000")))
        net = tot_deb - tot_cred

        # Debit/Credit column assignment
        if net > 0:
            deb_bal = net
            cred_bal = Decimal("0.0000")
        elif net < 0:
            deb_bal = Decimal("0.0000")
            cred_bal = abs(net)
        else:
            deb_bal = Decimal("0.0000")
            cred_bal = Decimal("0.0000")

        # Skip zero balance accounts if not requested and no gross activity
        if not include_zero_balances and deb_bal == 0 and cred_bal == 0 and tot_deb == 0 and tot_cred == 0:
            continue
        if not include_zero_balances and deb_bal == 0 and cred_bal == 0:
            continue

        parent = account_map.get(acct.parent_id) if acct.parent_id else None

        items.append(
            TrialBalanceItem(
                account_id=acct.id,
                account_code=acct.code,
                account_name=acct.name,
                account_type=acct.type,
                parent_code=parent.code if parent else None,
                parent_name=parent.name if parent else None,
                normal_balance=_get_normal_balance(acct.type),
                total_debits=tot_deb,
                total_credits=tot_cred,
                debit_balance=deb_bal,
                credit_balance=cred_bal,
            )
        )
        total_debits += deb_bal
        total_credits += cred_bal

    diff = abs(total_debits - total_credits)
    is_balanced = (diff == Decimal("0.0000"))

    return TrialBalanceReport(
        company_id=company.id,
        company_name=company.name,
        currency=company.currency,
        as_of_date=as_of_date,
        accounts=items,
        total_debits=total_debits,
        total_credits=total_credits,
        difference=diff,
        is_balanced=is_balanced,
        generated_at=datetime.now(timezone.utc),
    )


def get_income_statement(
    db: Session,
    company: Company,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> IncomeStatementReport:
    """
    Computes a date-range Income Statement (Profit & Loss) from POSTED journal lines.
    Revenues: Credit - Debit (credit-normal)
    Expenses: Debit - Credit (debit-normal)
    Net Income = Total Revenue - Total Expenses
    Categorizes expenses into COGS vs Operating Expenses if supported by COA taxonomy.
    """
    if end_date is None:
        end_date = date.today()
    if start_date is None:
        start_date = _get_fiscal_year_start(end_date, company.fiscal_year_start_month)

    if start_date > end_date:
        raise ValueError(f"Start date ({start_date}) cannot be after end date ({end_date}).")

    # 1. Fetch all revenue and expense accounts
    all_accounts = (
        db.execute(
            select(Account)
            .where(Account.company_id == company.id)
            .order_by(Account.code.asc())
        )
        .scalars()
        .all()
    )
    account_map: Dict[uuid.UUID, Account] = {a.id: a for a in all_accounts}

    # 2. Query period posted activity
    stmt = (
        select(
            JournalLine.account_id,
            func.coalesce(func.sum(JournalLine.debit), Decimal("0.0000")).label("tot_debit"),
            func.coalesce(func.sum(JournalLine.credit), Decimal("0.0000")).label("tot_credit"),
        )
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
            JournalEntry.date >= start_date,
            JournalEntry.date <= end_date,
        )
        .group_by(JournalLine.account_id)
    )
    results = db.execute(stmt).all()
    balance_map: Dict[uuid.UUID, Tuple[Decimal, Decimal]] = {
        row.account_id: (Decimal(str(row.tot_debit)), Decimal(str(row.tot_credit)))
        for row in results
    }

    revenue_items: List[IncomeStatementItem] = []
    cogs_items: List[IncomeStatementItem] = []
    opex_items: List[IncomeStatementItem] = []

    total_revenue = Decimal("0.0000")
    total_cogs = Decimal("0.0000")
    total_opex = Decimal("0.0000")

    for acct in all_accounts:
        if not acct.is_postable:
            continue

        tot_deb, tot_cred = balance_map.get(acct.id, (Decimal("0.0000"), Decimal("0.0000")))

        # Skip accounts with no activity
        if tot_deb == 0 and tot_cred == 0:
            continue

        parent = account_map.get(acct.parent_id) if acct.parent_id else None

        if acct.type == AccountType.REVENUE:
            # Credit-normal
            amt = tot_cred - tot_deb
            revenue_items.append(
                IncomeStatementItem(
                    account_id=acct.id,
                    account_code=acct.code,
                    account_name=acct.name,
                    account_type=acct.type,
                    parent_code=parent.code if parent else None,
                    parent_name=parent.name if parent else None,
                    category="REVENUE",
                    amount=amt,
                )
            )
            total_revenue += amt

        elif acct.type == AccountType.EXPENSE:
            # Debit-normal
            amt = tot_deb - tot_cred

            # Determine if COGS: parent code is 5000, starts with 5, or parent name contains COGS/Cost
            is_cogs = False
            if parent and (parent.code == "5000" or "cost" in parent.name.lower() or "cogs" in parent.name.lower()):
                is_cogs = True
            elif acct.code.startswith("5"):
                is_cogs = True

            category = "COGS" if is_cogs else "OPERATING_EXPENSE"
            item = IncomeStatementItem(
                account_id=acct.id,
                account_code=acct.code,
                account_name=acct.name,
                account_type=acct.type,
                parent_code=parent.code if parent else None,
                parent_name=parent.name if parent else None,
                category=category,
                amount=amt,
            )

            if is_cogs:
                cogs_items.append(item)
                total_cogs += amt
            else:
                opex_items.append(item)
                total_opex += amt

    total_expenses = total_cogs + total_opex
    net_income = total_revenue - total_expenses
    is_profit = (net_income >= Decimal("0.0000"))

    cogs_section = None
    gross_profit = None
    operating_income = None

    if len(cogs_items) > 0 or any(a.code.startswith("5") for a in all_accounts if a.type == AccountType.EXPENSE):
        cogs_section = IncomeStatementSection(
            title="Cost of Goods Sold (COGS)",
            items=cogs_items,
            total=total_cogs,
        )
        gross_profit = total_revenue - total_cogs
        operating_income = gross_profit - total_opex
    else:
        gross_profit = total_revenue
        operating_income = total_revenue - total_opex

    return IncomeStatementReport(
        company_id=company.id,
        company_name=company.name,
        currency=company.currency,
        start_date=start_date,
        end_date=end_date,
        revenue=IncomeStatementSection(
            title="Operating Revenue",
            items=revenue_items,
            total=total_revenue,
        ),
        cogs=cogs_section,
        gross_profit=gross_profit,
        operating_expenses=IncomeStatementSection(
            title="Operating Expenses (OPEX)",
            items=opex_items,
            total=total_opex,
        ),
        operating_income=operating_income,
        total_revenue=total_revenue,
        total_expenses=total_expenses,
        net_income=net_income,
        is_profit=is_profit,
        generated_at=datetime.now(timezone.utc),
    )


def get_balance_sheet(
    db: Session,
    company: Company,
    as_of_date: Optional[date] = None,
) -> BalanceSheetReport:
    """
    Computes a date-specific Balance Sheet enforcing:
    Assets = Liabilities + Equity
    Accounting for unclosed current and prior fiscal year earnings
    derived dynamically from posted revenue and expense journal lines.
    """
    if as_of_date is None:
        as_of_date = date.today()

    fy_start = _get_fiscal_year_start(as_of_date, company.fiscal_year_start_month)

    # 1. Fetch all accounts for lookups
    all_accounts = (
        db.execute(
            select(Account)
            .where(Account.company_id == company.id)
            .order_by(Account.code.asc())
        )
        .scalars()
        .all()
    )
    account_map: Dict[uuid.UUID, Account] = {a.id: a for a in all_accounts}

    # 2. Query cumulative posted balances up to as_of_date
    stmt = (
        select(
            JournalLine.account_id,
            func.coalesce(func.sum(JournalLine.debit), Decimal("0.0000")).label("tot_debit"),
            func.coalesce(func.sum(JournalLine.credit), Decimal("0.0000")).label("tot_credit"),
        )
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
            JournalEntry.date <= as_of_date,
        )
        .group_by(JournalLine.account_id)
    )
    balance_map: Dict[uuid.UUID, Tuple[Decimal, Decimal]] = {
        row.account_id: (Decimal(str(row.tot_debit)), Decimal(str(row.tot_credit)))
        for row in db.execute(stmt).all()
    }

    # 3. Query unclosed P&L split: Current Fiscal Year vs Prior Years
    stmt_cur_pnl = (
        select(
            Account.type,
            func.coalesce(func.sum(JournalLine.debit), Decimal("0.0000")),
            func.coalesce(func.sum(JournalLine.credit), Decimal("0.0000")),
        )
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .join(Account, JournalLine.account_id == Account.id)
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
            JournalEntry.date >= fy_start,
            JournalEntry.date <= as_of_date,
            Account.type.in_([AccountType.REVENUE, AccountType.EXPENSE]),
        )
        .group_by(Account.type)
    )
    cur_pnl_rows = db.execute(stmt_cur_pnl).all()
    cur_rev = Decimal("0.0000")
    cur_exp = Decimal("0.0000")
    for row_type, deb, cred in cur_pnl_rows:
        if row_type == AccountType.REVENUE:
            cur_rev += (Decimal(str(cred)) - Decimal(str(deb)))
        elif row_type == AccountType.EXPENSE:
            cur_exp += (Decimal(str(deb)) - Decimal(str(cred)))
    current_period_earnings = cur_rev - cur_exp

    stmt_prior_pnl = (
        select(
            Account.type,
            func.coalesce(func.sum(JournalLine.debit), Decimal("0.0000")),
            func.coalesce(func.sum(JournalLine.credit), Decimal("0.0000")),
        )
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .join(Account, JournalLine.account_id == Account.id)
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
            JournalEntry.date < fy_start,
            Account.type.in_([AccountType.REVENUE, AccountType.EXPENSE]),
        )
        .group_by(Account.type)
    )
    prior_pnl_rows = db.execute(stmt_prior_pnl).all()
    prior_rev = Decimal("0.0000")
    prior_exp = Decimal("0.0000")
    for row_type, deb, cred in prior_pnl_rows:
        if row_type == AccountType.REVENUE:
            prior_rev += (Decimal(str(cred)) - Decimal(str(deb)))
        elif row_type == AccountType.EXPENSE:
            prior_exp += (Decimal(str(deb)) - Decimal(str(cred)))
    prior_unclosed_earnings = prior_rev - prior_exp

    total_retained_earnings = prior_unclosed_earnings + current_period_earnings

    # 4. Classify Balance Sheet Accounts
    current_assets: List[BalanceSheetItem] = []
    non_current_assets: List[BalanceSheetItem] = []
    current_liabilities: List[BalanceSheetItem] = []
    long_term_liabilities: List[BalanceSheetItem] = []
    equity_accounts: List[BalanceSheetItem] = []

    total_current_assets = Decimal("0.0000")
    total_non_current_assets = Decimal("0.0000")
    total_current_liabilities = Decimal("0.0000")
    total_long_term_liabilities = Decimal("0.0000")
    equity_accounts_total = Decimal("0.0000")

    for acct in all_accounts:
        if not acct.is_postable:
            continue

        tot_deb, tot_cred = balance_map.get(acct.id, (Decimal("0.0000"), Decimal("0.0000")))

        # Only include accounts that have financial activity or are real balance sheet accounts
        if tot_deb == 0 and tot_cred == 0:
            continue

        parent = account_map.get(acct.parent_id) if acct.parent_id else None

        if acct.type == AccountType.ASSET:
            # Debit-normal: Dr - Cr. Contra-assets naturally reduce total assets!
            bal = tot_deb - tot_cred

            is_non_current = False
            if parent and (parent.code == "1500" or "non-current" in parent.name.lower() or "fixed" in parent.name.lower()):
                is_non_current = True
            elif acct.code.startswith("15") or acct.code.startswith("16") or acct.code.startswith("17"):
                is_non_current = True

            subcat = "NON_CURRENT_ASSET" if is_non_current else "CURRENT_ASSET"
            item = BalanceSheetItem(
                account_id=acct.id,
                account_code=acct.code,
                account_name=acct.name,
                account_type=acct.type,
                parent_code=parent.code if parent else None,
                parent_name=parent.name if parent else None,
                subcategory=subcat,
                balance=bal,
            )
            if is_non_current:
                non_current_assets.append(item)
                total_non_current_assets += bal
            else:
                current_assets.append(item)
                total_current_assets += bal

        elif acct.type == AccountType.LIABILITY:
            # Credit-normal: Cr - Dr
            bal = tot_cred - tot_deb

            is_long_term = False
            if parent and (parent.code == "2500" or "long-term" in parent.name.lower() or "non-current" in parent.name.lower()):
                is_long_term = True
            elif acct.code.startswith("25") or acct.code.startswith("26"):
                is_long_term = True

            subcat = "LONG_TERM_LIABILITY" if is_long_term else "CURRENT_LIABILITY"
            item = BalanceSheetItem(
                account_id=acct.id,
                account_code=acct.code,
                account_name=acct.name,
                account_type=acct.type,
                parent_code=parent.code if parent else None,
                parent_name=parent.name if parent else None,
                subcategory=subcat,
                balance=bal,
            )
            if is_long_term:
                long_term_liabilities.append(item)
                total_long_term_liabilities += bal
            else:
                current_liabilities.append(item)
                total_current_liabilities += bal

        elif acct.type == AccountType.EQUITY:
            # Credit-normal: Cr - Dr
            bal = tot_cred - tot_deb
            item = BalanceSheetItem(
                account_id=acct.id,
                account_code=acct.code,
                account_name=acct.name,
                account_type=acct.type,
                parent_code=parent.code if parent else None,
                parent_name=parent.name if parent else None,
                subcategory="EQUITY",
                balance=bal,
            )
            equity_accounts.append(item)
            equity_accounts_total += bal

    total_assets = total_current_assets + total_non_current_assets
    total_liabilities = total_current_liabilities + total_long_term_liabilities
    total_equity = equity_accounts_total + total_retained_earnings
    total_liabilities_and_equity = total_liabilities + total_equity

    difference = total_assets - total_liabilities_and_equity
    is_balanced = (difference == Decimal("0.0000"))

    reconciliation_note = None
    if not is_balanced:
        reconciliation_note = (
            f"Accounting discrepancy detected: Total Assets differ from Total Liabilities + Equity "
            f"by {company.currency} {abs(difference):,.2f}. Please review unposted or single-sided entries."
        )

    return BalanceSheetReport(
        company_id=company.id,
        company_name=company.name,
        currency=company.currency,
        as_of_date=as_of_date,
        fiscal_year_start=fy_start,
        current_assets=BalanceSheetSection(
            title="Current Assets",
            items=current_assets,
            total=total_current_assets,
        ),
        non_current_assets=BalanceSheetSection(
            title="Non-Current & Fixed Assets",
            items=non_current_assets,
            total=total_non_current_assets,
        ),
        total_assets=total_assets,
        current_liabilities=BalanceSheetSection(
            title="Current Liabilities",
            items=current_liabilities,
            total=total_current_liabilities,
        ),
        long_term_liabilities=BalanceSheetSection(
            title="Long-Term Liabilities",
            items=long_term_liabilities,
            total=total_long_term_liabilities,
        ),
        total_liabilities=total_liabilities,
        equity_accounts=BalanceSheetSection(
            title="Stockholders' Equity Accounts",
            items=equity_accounts,
            total=equity_accounts_total,
        ),
        prior_unclosed_earnings=prior_unclosed_earnings,
        current_period_earnings=current_period_earnings,
        total_retained_earnings=total_retained_earnings,
        total_equity=total_equity,
        total_liabilities_and_equity=total_liabilities_and_equity,
        difference=difference,
        is_balanced=is_balanced,
        reconciliation_note=reconciliation_note,
        generated_at=datetime.now(timezone.utc),
    )

