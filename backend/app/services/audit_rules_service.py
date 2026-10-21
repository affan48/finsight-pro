"""
FinSight Pro — Audit Rules Engine (LedgerLens Smart Audit)
Deterministic accounting rules and statistical checks for detecting anomalies,
duplicate postings, unusual transaction sizes, and period-end concentrations.
"""
import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Dict, List, Optional, Any, Tuple
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import Session
from app.models.company import Company
from app.models.account import Account, AccountType
from app.models.journal import JournalEntry, JournalLine, JournalEntryStatus
from app.models.audit import AuditFinding, AuditSeverity, FindingStatus, AuditFindingType


def _calculate_median(values: List[Decimal]) -> Decimal:
    """Calculate the exact median of a list of Decimals."""
    if not values:
        return Decimal("0.0000")
    sorted_vals = sorted(values)
    n = len(sorted_vals)
    mid = n // 2
    if n % 2 == 1:
        return sorted_vals[mid]
    else:
        return (sorted_vals[mid - 1] + sorted_vals[mid]) / Decimal("2")


def _calculate_quartiles(values: List[Decimal]) -> Tuple[Decimal, Decimal, Decimal]:
    """Calculate Q1 (25th percentile), Median (50th), and Q3 (75th percentile)."""
    if not values:
        return Decimal("0.0000"), Decimal("0.0000"), Decimal("0.0000")
    sorted_vals = sorted(values)
    n = len(sorted_vals)
    median = _calculate_median(sorted_vals)
    mid = n // 2
    if n % 2 == 1:
        lower_half = sorted_vals[:mid]
        upper_half = sorted_vals[mid + 1:]
    else:
        lower_half = sorted_vals[:mid]
        upper_half = sorted_vals[mid:]
    q1 = _calculate_median(lower_half) if lower_half else sorted_vals[0]
    q3 = _calculate_median(upper_half) if upper_half else sorted_vals[-1]
    return q1, median, q3


# ==============================================================================
# AUDIT CHECK 1: POTENTIAL DUPLICATE TRANSACTIONS
# ==============================================================================

def check_potential_duplicates(
    db: Session,
    company: Company,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    window_days: int = 3,
) -> List[Dict[str, Any]]:
    """
    Detects potential duplicate postings using normalized debit/credit account signatures
    and exact amounts within a configurable day window. Excludes intentional reversals.
    """
    stmt = (
        select(JournalEntry)
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
            JournalEntry.reversal_of_id.is_(None),
            JournalEntry.reversed_by_id.is_(None),
        )
        .order_by(JournalEntry.date.asc(), JournalEntry.entry_number.asc())
    )
    if date_from:
        stmt = stmt.where(JournalEntry.date >= date_from)
    if date_to:
        stmt = stmt.where(JournalEntry.date <= date_to)

    entries = db.execute(stmt).scalars().all()

    # Pre-fetch lines and build entry signatures
    # Signature: (sorted_debit_tuples, sorted_credit_tuples, total_debit)
    entry_data: List[Dict[str, Any]] = []
    for entry in entries:
        debits = []
        credits = []
        total_amt = Decimal("0.0000")
        affected_acct_codes = []

        for line in entry.lines:
            acct_code = line.account.code if line.account else str(line.account_id)
            affected_acct_codes.append(acct_code)
            if line.debit > 0:
                debits.append((str(line.account_id), line.debit))
                total_amt += line.debit
            if line.credit > 0:
                credits.append((str(line.account_id), line.credit))

        debits.sort(key=lambda x: (x[0], x[1]))
        credits.sort(key=lambda x: (x[0], x[1]))

        entry_data.append({
            "entry": entry,
            "debit_sig": tuple(debits),
            "credit_sig": tuple(credits),
            "total_amount": total_amt,
            "affected_accounts": sorted(list(set(affected_acct_codes))),
            "date": entry.date,
        })

    findings: List[Dict[str, Any]] = []
    flagged_pairs = set()

    for i in range(len(entry_data)):
        for j in range(i + 1, len(entry_data)):
            e1 = entry_data[i]
            e2 = entry_data[j]

            # Check matching signatures and amounts
            if (
                e1["debit_sig"] == e2["debit_sig"]
                and e1["credit_sig"] == e2["credit_sig"]
                and e1["total_amount"] == e2["total_amount"]
                and e1["total_amount"] > 0
            ):
                days_diff = abs((e2["date"] - e1["date"]).days)
                if days_diff <= window_days:
                    pair_key = tuple(sorted([str(e1["entry"].id), str(e2["entry"].id)]))
                    if pair_key in flagged_pairs:
                        continue
                    flagged_pairs.add(pair_key)

                    # Determine severity based on amount
                    severity = AuditSeverity.HIGH if e2["total_amount"] >= Decimal("50000") else AuditSeverity.MEDIUM

                    findings.append({
                        "company_id": company.id,
                        "journal_entry_id": e2["entry"].id,
                        "finding_type": AuditFindingType.POTENTIAL_DUPLICATE,
                        "severity": severity,
                        "rule_code": "RULE_DUP_01",
                        "title": f"Potential Duplicate Entry: {e2['entry'].entry_number}",
                        "explanation": (
                            f"Journal Entry #{e2['entry'].entry_number} ({company.currency} {e2['total_amount']:,.2f} on {e2['date']}) "
                            f"shares identical debit/credit accounts and amount with #{e1['entry'].entry_number} posted on {e1['date']} "
                            f"({days_diff} day(s) apart). Verify if this is an unintentional duplicate billing or separate valid transaction."
                        ),
                        "evidence_json": {
                            "counterpart_entry_id": str(e1["entry"].id),
                            "counterpart_entry_number": e1["entry"].entry_number,
                            "counterpart_date": str(e1["date"]),
                            "matched_amount": str(e2["total_amount"]),
                            "days_difference": days_diff,
                            "detection_window_days": window_days,
                            "counterpart_description": e1["entry"].description,
                            "current_description": e2["entry"].description,
                            "counterpart_reference": e1["entry"].reference,
                            "current_reference": e2["entry"].reference,
                        },
                        "affected_accounts": e2["affected_accounts"],
                        "transaction_amount": e2["total_amount"],
                    })

    return findings


# ==============================================================================
# AUDIT CHECK 2: UNUSUALLY LARGE TRANSACTIONS (STATISTICAL OUTLIERS)
# ==============================================================================

def check_unusually_large_transactions(
    db: Session,
    company: Company,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    min_history_threshold: int = 4,
    iqr_multiplier: float = 2.5,
) -> List[Dict[str, Any]]:
    """
    Evaluates account-specific transaction history using robust statistics (Median, Q1, Q3, IQR).
    Flags amounts exceeding the upper fence Q3 + (multiplier * IQR) when sufficient data exists.
    """
    # 1. Fetch all expense and asset accounts for the company
    accts = db.execute(
        select(Account).where(
            Account.company_id == company.id,
            Account.is_postable.is_(True),
            Account.type.in_([AccountType.EXPENSE, AccountType.ASSET]),
        )
    ).scalars().all()
    acct_map = {a.id: a for a in accts}

    findings: List[Dict[str, Any]] = []

    for acct in accts:
        # Fetch all posted lines for this account across history
        lines_stmt = (
            select(JournalLine, JournalEntry)
            .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
            .where(
                JournalEntry.company_id == company.id,
                JournalEntry.status == JournalEntryStatus.POSTED,
                JournalLine.account_id == acct.id,
            )
            .order_by(JournalEntry.date.asc())
        )
        all_lines = db.execute(lines_stmt).all()

        if len(all_lines) < min_history_threshold:
            # Insufficient historical baseline: do not invent statistical anomalies
            continue

        # Extract magnitudes (debit for expense/asset)
        amounts = [Decimal(str(l.JournalLine.debit if l.JournalLine.debit > 0 else l.JournalLine.credit)) for l in all_lines if (l.JournalLine.debit > 0 or l.JournalLine.credit > 0)]
        if not amounts:
            continue

        q1, median, q3 = _calculate_quartiles(amounts)
        iqr = q3 - q1

        # Upper threshold fence
        mult_dec = Decimal(str(iqr_multiplier))
        upper_fence = q3 + (mult_dec * (iqr if iqr > 0 else median))
        if upper_fence <= 0:
            upper_fence = median * Decimal("2.0")

        # Evaluate target window lines
        for line, entry in all_lines:
            if date_from and entry.date < date_from:
                continue
            if date_to and entry.date > date_to:
                continue

            amt = Decimal(str(line.debit if line.debit > 0 else line.credit))

            if amt > upper_fence and amt > median * Decimal("1.75"):
                ratio_to_median = (amt / median).quantize(Decimal("0.01")) if median > 0 else Decimal("0.00")
                severity = AuditSeverity.HIGH if ratio_to_median >= Decimal("3.0") else AuditSeverity.MEDIUM

                findings.append({
                    "company_id": company.id,
                    "journal_entry_id": entry.id,
                    "finding_type": AuditFindingType.UNUSUAL_AMOUNT,
                    "severity": severity,
                    "rule_code": "RULE_STAT_AMOUNT_01",
                    "title": f"Unusually Large Transaction: {acct.code} {acct.name}",
                    "explanation": (
                        f"Entry #{entry.entry_number} contains an amount of {company.currency} {amt:,.2f} for account {acct.code} ({acct.name}), "
                        f"which is {ratio_to_median}x the historical median ({company.currency} {median:,.2f}) and exceeds the statistical upper threshold "
                        f"of {company.currency} {upper_fence:,.2f}."
                    ),
                    "evidence_json": {
                        "account_code": acct.code,
                        "account_name": acct.name,
                        "transaction_amount": str(amt),
                        "historical_sample_size": len(amounts),
                        "median_amount": str(median),
                        "q1_amount": str(q1),
                        "q3_amount": str(q3),
                        "iqr_amount": str(iqr),
                        "upper_threshold": str(upper_fence),
                        "ratio_to_median": str(ratio_to_median),
                    },
                    "affected_accounts": [acct.code],
                    "transaction_amount": amt,
                })

    return findings


# ==============================================================================
# AUDIT CHECK 3: UNUSUAL POSTING FREQUENCY (SPIKES)
# ==============================================================================

def check_unusual_posting_frequency(
    db: Session,
    company: Company,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    spike_multiplier: float = 3.0,
) -> List[Dict[str, Any]]:
    """
    Identifies calendar days with an abnormal spike in posted journal entries compared
    to the company's average daily posting volume.
    """
    stmt = (
        select(JournalEntry.date, func.count(JournalEntry.id).label("entry_count"))
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
        )
        .group_by(JournalEntry.date)
        .order_by(JournalEntry.date.asc())
    )
    results = db.execute(stmt).all()

    if len(results) < 5:
        return []

    counts = [r.entry_count for r in results]
    avg_count = sum(counts) / len(counts)
    threshold = max(5, int(avg_count * spike_multiplier))

    findings: List[Dict[str, Any]] = []

    for r in results:
        day_date = r.date
        count = r.entry_count

        if date_from and day_date < date_from:
            continue
        if date_to and day_date > date_to:
            continue

        if count >= threshold:
            # Find the entries on that day
            day_entries = db.execute(
                select(JournalEntry).where(
                    JournalEntry.company_id == company.id,
                    JournalEntry.status == JournalEntryStatus.POSTED,
                    JournalEntry.date == day_date,
                )
            ).scalars().all()

            if not day_entries:
                continue

            lead_entry = day_entries[0]
            affected_codes = set()
            day_total = Decimal("0.0000")

            for e in day_entries:
                for l in e.lines:
                    if l.debit > 0:
                        day_total += l.debit
                    if l.account:
                        affected_codes.add(l.account.code)

            findings.append({
                "company_id": company.id,
                "journal_entry_id": lead_entry.id,
                "finding_type": AuditFindingType.UNUSUAL_FREQUENCY,
                "severity": AuditSeverity.LOW,
                "rule_code": "RULE_FREQ_SPIKE_01",
                "title": f"High Transaction Volume Spike on {day_date}",
                "explanation": (
                    f"A total of {count} journal entries were posted on {day_date}, which is {count / max(1, avg_count):.1f}x "
                    f"the company's daily average ({avg_count:.1f} entries/day). Review batch postings and integrations for duplicated batch runs."
                ),
                "evidence_json": {
                    "spike_date": str(day_date),
                    "day_entry_count": count,
                    "company_daily_average": f"{avg_count:.2f}",
                    "threshold_applied": threshold,
                    "day_total_debits": str(day_total),
                    "sample_entry_numbers": [e.entry_number for e in day_entries[:5]],
                },
                "affected_accounts": sorted(list(affected_codes)),
                "transaction_amount": day_total,
            })

    return findings


# ==============================================================================
# AUDIT CHECK 4: ROUND AMOUNT PATTERNS
# ==============================================================================

def check_round_amount_patterns(
    db: Session,
    company: Company,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    min_amount: Decimal = Decimal("25000.0000"),
) -> List[Dict[str, Any]]:
    """
    Identifies unusually large round amounts in operating expense transactions.
    Contextual indicator: does not claim fraud, provides operational guidance.
    """
    stmt = (
        select(JournalLine, JournalEntry, Account)
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .join(Account, JournalLine.account_id == Account.id)
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
            Account.type == AccountType.EXPENSE,
            JournalLine.debit >= min_amount,
        )
    )
    if date_from:
        stmt = stmt.where(JournalEntry.date >= date_from)
    if date_to:
        stmt = stmt.where(JournalEntry.date <= date_to)

    results = db.execute(stmt).all()
    findings: List[Dict[str, Any]] = []

    for line, entry, acct in results:
        amt = Decimal(str(line.debit))
        # Check if divisible by 10,000 with 0 cents
        is_round_10k = (amt % Decimal("10000") == 0) and (amt == amt.to_integral_value())

        if is_round_10k:
            findings.append({
                "company_id": company.id,
                "journal_entry_id": entry.id,
                "finding_type": AuditFindingType.ROUND_AMOUNT,
                "severity": AuditSeverity.LOW,
                "rule_code": "RULE_ROUND_01",
                "title": f"Large Round Amount in Expense: #{entry.entry_number}",
                "explanation": (
                    f"Entry #{entry.entry_number} records a large round expense of {company.currency} {amt:,.2f} on {acct.code} ({acct.name}). "
                    f"While round sums occur in fixed agreements or retainers, large round disbursements in operating expenses warrant review."
                ),
                "evidence_json": {
                    "account_code": acct.code,
                    "account_name": acct.name,
                    "exact_amount": str(amt),
                    "divisible_by": "10000",
                    "entry_description": entry.description,
                    "entry_reference": entry.reference,
                },
                "affected_accounts": [acct.code],
                "transaction_amount": amt,
            })

    return findings


# ==============================================================================
# AUDIT CHECK 5: UNUSUAL JOURNAL REVERSALS
# ==============================================================================

def check_unusual_reversals(
    db: Session,
    company: Company,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> List[Dict[str, Any]]:
    """
    Identifies patterns of frequent reversals or repeated corrections on the same account.
    """
    stmt = (
        select(JournalEntry)
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
            JournalEntry.reversal_of_id.is_not(None),
        )
        .order_by(JournalEntry.date.desc())
    )
    if date_from:
        stmt = stmt.where(JournalEntry.date >= date_from)
    if date_to:
        stmt = stmt.where(JournalEntry.date <= date_to)

    reversal_entries = db.execute(stmt).scalars().all()
    findings: List[Dict[str, Any]] = []

    # Check for accounts experiencing repeated reversals
    account_reversal_counts: Dict[str, List[JournalEntry]] = {}
    for rev in reversal_entries:
        for line in rev.lines:
            if line.account:
                account_reversal_counts.setdefault(line.account.code, []).append(rev)

    for acct_code, entries in account_reversal_counts.items():
        if len(entries) >= 2:
            lead = entries[0]
            amt = sum((l.debit for l in lead.lines if l.debit > 0), Decimal("0.0000"))
            findings.append({
                "company_id": company.id,
                "journal_entry_id": lead.id,
                "finding_type": AuditFindingType.UNUSUAL_REVERSAL,
                "severity": AuditSeverity.MEDIUM,
                "rule_code": "RULE_REV_PATTERN_01",
                "title": f"Repeated Reversals on Account {acct_code}",
                "explanation": (
                    f"Account {acct_code} has experienced {len(entries)} reversal transactions in this period. "
                    f"Frequent adjustments may indicate posting uncertainty, miscommunication, or reconciliation difficulties."
                ),
                "evidence_json": {
                    "account_code": acct_code,
                    "reversal_count": len(entries),
                    "reversal_entry_numbers": [e.entry_number for e in entries[:5]],
                },
                "affected_accounts": [acct_code],
                "transaction_amount": amt,
            })

    return findings


# ==============================================================================
# AUDIT CHECK 6: PERIOD-END CONCENTRATION
# ==============================================================================

def check_period_end_concentration(
    db: Session,
    company: Company,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> List[Dict[str, Any]]:
    """
    Identifies high concentration of transactions posted during the final 3 days of a month,
    quarter, or fiscal year.
    """
    stmt = (
        select(JournalEntry)
        .where(
            JournalEntry.company_id == company.id,
            JournalEntry.status == JournalEntryStatus.POSTED,
        )
        .order_by(JournalEntry.date.asc())
    )
    if date_from:
        stmt = stmt.where(JournalEntry.date >= date_from)
    if date_to:
        stmt = stmt.where(JournalEntry.date <= date_to)

    entries = db.execute(stmt).scalars().all()
    findings: List[Dict[str, Any]] = []

    for entry in entries:
        d = entry.date
        # Check if day is within 3 days of month end
        # (day >= 28 for Feb or >= 29 for other months)
        import calendar
        _, last_day = calendar.monthrange(d.year, d.month)
        days_from_end = last_day - d.day

        if days_from_end <= 2:
            amt = sum((l.debit for l in entry.lines if l.debit > 0), Decimal("0.0000"))
            if amt >= Decimal("30000.0000"):
                findings.append({
                    "company_id": company.id,
                    "journal_entry_id": entry.id,
                    "finding_type": AuditFindingType.PERIOD_END_CONCENTRATION,
                    "severity": AuditSeverity.MEDIUM,
                    "rule_code": "RULE_PERIOD_END_01",
                    "title": f"Period-End Significant Transaction: #{entry.entry_number}",
                    "explanation": (
                        f"Entry #{entry.entry_number} for {company.currency} {amt:,.2f} was posted on {d} ({days_from_end} day(s) before month-end). "
                        f"Significant period-end postings should be reviewed to confirm proper cutoff and revenue/expense matching."
                    ),
                    "evidence_json": {
                        "posting_date": str(d),
                        "month_end_date": f"{d.year}-{d.month:02d}-{last_day:02d}",
                        "days_from_end": days_from_end,
                        "transaction_amount": str(amt),
                        "entry_description": entry.description,
                    },
                    "affected_accounts": [l.account.code for l in entry.lines if l.account],
                    "transaction_amount": amt,
                })

    return findings

