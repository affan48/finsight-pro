"""
FinSight Pro — Audit-to-Impact Simulation Service
Calculates hypothetical financial statement changes if a flagged accounting
finding (e.g. duplicate expense) were reversed.
Runs entirely in-memory with zero persistence to real accounting ledgers.
"""
import uuid
from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.company import Company
from app.models.account import Account, AccountType
from app.models.journal import JournalEntry, JournalLine, JournalEntryStatus
from app.models.audit import AuditFinding
from app.services import report_service


def simulate_finding_reversal_impact(
    db: Session,
    company: Company,
    finding_id: uuid.UUID,
    as_of_date: Optional[date] = None,
) -> Dict[str, Any]:
    """
    Simulates the hypothetical balance sheet and income statement effects of
    reversing the journal entry associated with an audit finding.
    Zero mutation of real database tables.
    """
    finding = db.execute(
        select(AuditFinding).where(
            AuditFinding.id == finding_id,
            AuditFinding.company_id == company.id,
        )
    ).scalar_one_or_none()

    if not finding:
        raise ValueError(f"Audit finding '{finding_id}' not found.")

    entry = db.execute(
        select(JournalEntry).where(JournalEntry.id == finding.journal_entry_id)
    ).scalar_one_or_none()

    if not entry:
        raise ValueError(f"Underlying journal entry for finding '{finding_id}' not found.")

    sim_date = as_of_date or entry.date

    # 1. Fetch baseline statement snapshots
    base_bs = report_service.get_balance_sheet(db, company, as_of_date=sim_date)
    base_is = report_service.get_income_statement(
        db, company,
        start_date=date(sim_date.year, 1, 1),
        end_date=sim_date,
    )

    # 2. Build hypothetical reversal lines (flipping original debits and credits)
    reversal_lines = []
    delta_asset = Decimal("0.0000")
    delta_liability = Decimal("0.0000")
    delta_equity = Decimal("0.0000")
    delta_revenue = Decimal("0.0000")
    delta_expense = Decimal("0.0000")
    delta_cash = Decimal("0.0000")

    affected_account_details = []

    for line in entry.lines:
        acct = line.account
        if not acct:
            acct = db.execute(select(Account).where(Account.id == line.account_id)).scalar_one_or_none()

        rev_debit = line.credit  # Flips
        rev_credit = line.debit  # Flips

        reversal_lines.append({
            "account_code": acct.code if acct else str(line.account_id),
            "account_name": acct.name if acct else "Unknown",
            "account_type": acct.type.value if acct else "ASSET",
            "debit": rev_debit,
            "credit": rev_credit,
            "description": f"Hypothetical reversal of line in {entry.entry_number}",
        })

        net_rev_effect = rev_debit - rev_credit  # Net debit

        if acct:
            is_cash_acct = any(term in acct.name.lower() for term in ["cash", "bank", "petty", "checking"])
            if is_cash_acct:
                delta_cash += net_rev_effect

            if acct.type == AccountType.ASSET:
                delta_asset += net_rev_effect
            elif acct.type == AccountType.LIABILITY:
                # Liabilities increase with credit, decrease with debit
                delta_liability += (rev_credit - rev_debit)
            elif acct.type == AccountType.EQUITY:
                delta_equity += (rev_credit - rev_debit)
            elif acct.type == AccountType.REVENUE:
                # Revenue increases with credit, decreases with debit
                delta_revenue += (rev_credit - rev_debit)
            elif acct.type == AccountType.EXPENSE:
                # Expenses increase with debit, decrease with credit
                delta_expense += (rev_debit - rev_credit)

            affected_account_details.append({
                "code": acct.code,
                "name": acct.name,
                "type": acct.type.value,
                "original_debit": line.debit,
                "original_credit": line.credit,
                "hypothetical_reversal_debit": rev_debit,
                "hypothetical_reversal_credit": rev_credit,
            })

    # Net income delta = delta_revenue - delta_expense
    # For example: if reversing a duplicate expense (credit expense 50k), delta_expense is -50k.
    # Net income increases by +50k!
    delta_net_income = delta_revenue - delta_expense

    # Baseline numbers
    base_assets = Decimal(str(base_bs.total_assets))
    base_liab = Decimal(str(base_bs.total_liabilities))
    base_eq = Decimal(str(base_bs.total_equity))
    base_ni = Decimal(str(base_is.net_income))

    # Simulated numbers
    sim_assets = base_assets + delta_asset
    sim_liab = base_liab + delta_liability
    sim_eq = base_eq + delta_equity + delta_net_income  # Equity includes retained earnings delta
    sim_ni = base_ni + delta_net_income

    # Integrity verification: Assets == Liabilities + Equity
    accounting_equation_holds = abs(sim_assets - (sim_liab + sim_eq)) < Decimal("0.01")

    def _make_metric(name: str, base: Decimal, sim: Decimal, diff: Decimal) -> Dict[str, Any]:
        pct = None
        if base != 0:
            pct = ((diff / abs(base)) * Decimal("100")).quantize(Decimal("0.01"))
        direction = "POSITIVE" if diff > 0 else ("NEGATIVE" if diff < 0 else "NEUTRAL")
        return {
            "metric_name": name,
            "baseline_value": base,
            "simulated_value": sim,
            "difference": diff,
            "percentage_change": pct,
            "impact_direction": direction,
        }

    return {
        "finding_id": finding.id,
        "finding_title": finding.title,
        "finding_type": finding.finding_type.value,
        "original_entry_number": entry.entry_number,
        "original_entry_date": entry.date,
        "transaction_amount": finding.transaction_amount,
        "currency": company.currency,
        "reversal_journal_lines": reversal_lines,
        "net_income": _make_metric("Net Income", base_ni, sim_ni, delta_net_income),
        "total_assets": _make_metric("Total Assets", base_assets, sim_assets, delta_asset),
        "total_liabilities": _make_metric("Total Liabilities", base_liab, sim_liab, delta_liability),
        "total_equity": _make_metric("Total Equity", base_eq, sim_eq, (delta_equity + delta_net_income)),
        "cash_delta": _make_metric("Cash / Liquid Position", Decimal("0.0000"), delta_cash, delta_cash),
        "affected_accounts": affected_account_details,
        "explanation": (
            f"If entry #{entry.entry_number} is reversed, net income would change by {company.currency} {delta_net_income:+,.2f} "
            f"and total assets would change by {company.currency} {delta_asset:+,.2f}. "
            f"No entries have been posted to the database."
        ),
        "recommendation": "Confirm invoices with the vendor before executing a real journal reversal in General Journal.",
        "accounting_equation_holds": accounting_equation_holds,
        "disclaimer": "This is a hypothetical simulation. Real accounting ledgers have not been altered.",
    }

