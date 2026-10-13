import uuid
from datetime import date
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import select, func, and_
from sqlalchemy.orm import Session
from app.models.journal import JournalEntry, JournalLine, JournalEntryStatus
from app.models.account import Account, AccountType
from app.schemas.ledger import (
    AccountLedgerReport,
    LedgerTransaction,
    LedgerAccountSummaryItem,
)

def _get_normal_balance(acct_type: AccountType) -> str:
    """Returns 'Debit' for Asset and Expense; 'Credit' for Liability, Equity, Revenue."""
    if acct_type in (AccountType.ASSET, AccountType.EXPENSE):
        return "Debit"
    return "Credit"

def _format_balance(signed_amount: Decimal, acct_type: AccountType) -> str:
    """
    Formats running balance cleanly:
    e.g. '$10,500.00 Dr' or '$4,200.00 Cr'
    """
    if signed_amount == 0:
        return "$0.00"
    
    abs_amt = abs(signed_amount)
    formatted_num = f"${abs_amt:,.2f}"
    
    if signed_amount > 0:
        return f"{formatted_num} Dr"
    else:
        return f"{formatted_num} Cr"

def _get_balance_type(signed_amount: Decimal) -> str:
    if signed_amount > 0:
        return "Dr"
    elif signed_amount < 0:
        return "Cr"
    return "Zero"


def get_account_ledger(
    db: Session,
    company_id: uuid.UUID,
    account_id: uuid.UUID,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> AccountLedgerReport:
    """
    Generates an account-wise General Ledger statement from POSTED journal lines.
    DRAFT entries are strictly omitted.
    """
    # 1. Fetch and validate account
    account = db.execute(
        select(Account).where(
            Account.id == account_id,
            Account.company_id == company_id
        )
    ).scalar_one_or_none()

    if not account:
        raise ValueError(f"Account {account_id} not found in this company.")

    normal_bal = _get_normal_balance(account.type)

    # 2. Calculate Opening Balance (posted lines strictly before start_date)
    opening_balance = Decimal("0.0000")
    if start_date:
        stmt_opening = (
            select(
                func.coalesce(func.sum(JournalLine.debit), Decimal("0.0000")),
                func.coalesce(func.sum(JournalLine.credit), Decimal("0.0000")),
            )
            .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
            .where(
                JournalEntry.company_id == company_id,
                JournalEntry.status == JournalEntryStatus.POSTED,
                JournalLine.account_id == account_id,
                JournalEntry.date < start_date,
            )
        )
        op_deb, op_cred = db.execute(stmt_opening).one()
        opening_balance = Decimal(str(op_deb)) - Decimal(str(op_cred))

    # 3. Query Period Transactions (POSTED only)
    stmt_tx = (
        select(JournalLine, JournalEntry)
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .where(
            JournalEntry.company_id == company_id,
            JournalEntry.status == JournalEntryStatus.POSTED,
            JournalLine.account_id == account_id,
        )
    )

    if start_date:
        stmt_tx = stmt_tx.where(JournalEntry.date >= start_date)
    if end_date:
        stmt_tx = stmt_tx.where(JournalEntry.date <= end_date)

    stmt_tx = stmt_tx.order_by(
        JournalEntry.date.asc(),
        JournalEntry.entry_number.asc(),
        JournalLine.line_number.asc(),
    )
    rows = db.execute(stmt_tx).all()

    # 4. Iterate and compute Running Balances row by row
    running_balance = opening_balance
    tx_list: List[LedgerTransaction] = []
    total_debits = Decimal("0.0000")
    total_credits = Decimal("0.0000")

    for line, entry in rows:
        total_debits += line.debit
        total_credits += line.credit
        signed_change = line.debit - line.credit
        running_balance += signed_change

        tx_list.append(
            LedgerTransaction(
                line_id=line.id,
                journal_entry_id=entry.id,
                entry_number=entry.entry_number,
                date=entry.date,
                reference=entry.reference,
                description=line.description or entry.description,
                debit=line.debit,
                credit=line.credit,
                signed_amount=signed_change,
                running_balance=running_balance,
                running_balance_type=_get_balance_type(running_balance),
                running_balance_formatted=_format_balance(running_balance, account.type),
            )
        )

    # 5. Compute Period Summary
    net_change = total_debits - total_credits
    closing_balance = opening_balance + net_change

    return AccountLedgerReport(
        account_id=account.id,
        account_code=account.code,
        account_name=account.name,
        account_type=account.type,
        normal_balance=normal_bal,
        start_date=start_date,
        end_date=end_date,
        opening_balance=opening_balance,
        opening_balance_type=_get_balance_type(opening_balance),
        total_debits=total_debits,
        total_credits=total_credits,
        net_change=net_change,
        closing_balance=closing_balance,
        closing_balance_type=_get_balance_type(closing_balance),
        closing_balance_formatted=_format_balance(closing_balance, account.type),
        transaction_count=len(tx_list),
        transactions=tx_list,
    )


def get_ledger_summary(
    db: Session,
    company_id: uuid.UUID,
    as_of_date: Optional[date] = None,
) -> List[LedgerAccountSummaryItem]:
    """
    Returns ledger balance summary across all postable accounts.
    Allows quick account-by-account balance lookup.
    """
    accounts = (
        db.execute(
            select(Account)
            .where(
                Account.company_id == company_id,
                Account.is_postable == True,
            )
            .order_by(Account.code.asc())
        )
        .scalars()
        .all()
    )

    summary_items: List[LedgerAccountSummaryItem] = []
    for acct in accounts:
        stmt = (
            select(
                func.coalesce(func.sum(JournalLine.debit), Decimal("0.0000")),
                func.coalesce(func.sum(JournalLine.credit), Decimal("0.0000")),
                func.count(JournalLine.id),
            )
            .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
            .where(
                JournalEntry.company_id == company_id,
                JournalEntry.status == JournalEntryStatus.POSTED,
                JournalLine.account_id == acct.id,
            )
        )
        if as_of_date:
            stmt = stmt.where(JournalEntry.date <= as_of_date)

        tot_deb, tot_cred, count = db.execute(stmt).one()
        tot_deb = Decimal(str(tot_deb))
        tot_cred = Decimal(str(tot_cred))
        net_bal = tot_deb - tot_cred

        summary_items.append(
            LedgerAccountSummaryItem(
                account_id=acct.id,
                code=acct.code,
                name=acct.name,
                type=acct.type,
                normal_balance=_get_normal_balance(acct.type),
                total_debits=tot_deb,
                total_credits=tot_cred,
                net_balance=net_bal,
                balance_type=_get_balance_type(net_bal),
                balance_formatted=_format_balance(net_bal, acct.type),
                posted_lines_count=count,
            )
        )

    return summary_items

