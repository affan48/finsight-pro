import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Dict, List, Optional
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import Session
from app.models.journal import JournalEntry, JournalLine, JournalEntryStatus
from app.models.account import Account
from app.schemas.journal import (
    JournalEntryCreate,
    JournalEntryUpdate,
    JournalEntryResponse,
    JournalLineResponse,
)

class JournalServiceError(ValueError):
    """Base exception for journal operations."""
    pass

class JournalNotFoundError(JournalServiceError):
    pass

class JournalImmutableError(JournalServiceError):
    """Raised when attempting to modify or delete a posted/void entry."""
    pass

class DuplicatePostingError(JournalServiceError):
    """Raised when an entry is already posted."""
    pass

class DuplicateReversalError(JournalServiceError):
    """Raised when attempting to reverse an entry that is already reversed."""
    pass

class AccountPostingValidationError(JournalServiceError):
    """Raised when an account is invalid, inactive, non-postable, or from another company."""
    pass

class UnbalancedJournalError(JournalServiceError):
    """Raised when debits do not match credits or total debit is zero."""
    pass


def _format_entry_response(entry: JournalEntry, db: Session) -> JournalEntryResponse:
    """Helper to convert JournalEntry model to validated response with account metadata."""
    # Pre-fetch account codes and names for lines
    account_ids = [l.account_id for l in entry.lines]
    acct_map: Dict[uuid.UUID, Account] = {}
    if account_ids:
        accounts = db.execute(select(Account).where(Account.id.in_(account_ids))).scalars().all()
        acct_map = {a.id: a for a in accounts}

    lines_res: List[JournalLineResponse] = []
    tot_debit = Decimal("0.0000")
    tot_credit = Decimal("0.0000")

    for line in sorted(entry.lines, key=lambda l: l.line_number):
        acct = acct_map.get(line.account_id)
        tot_debit += line.debit
        tot_credit += line.credit
        lines_res.append(JournalLineResponse(
            id=line.id,
            journal_entry_id=line.journal_entry_id,
            account_id=line.account_id,
            account_code=acct.code if acct else None,
            account_name=acct.name if acct else None,
            account_type=acct.type.value if acct else None,
            description=line.description,
            debit=line.debit,
            credit=line.credit,
            line_number=line.line_number,
        ))

    # Reverse link reference lookups
    reversal_entry_num = None
    if entry.reversal_of_id:
        rev_of = db.get(JournalEntry, entry.reversal_of_id)
        if rev_of:
            reversal_entry_num = rev_of.entry_number

    reversed_entry_num = None
    if entry.reversed_by_id:
        rev_by = db.get(JournalEntry, entry.reversed_by_id)
        if rev_by:
            reversed_entry_num = rev_by.entry_number

    return JournalEntryResponse(
        id=entry.id,
        company_id=entry.company_id,
        entry_number=entry.entry_number,
        date=entry.date,
        description=entry.description,
        reference=entry.reference,
        status=entry.status,
        posted_at=entry.posted_at,
        posted_by=entry.posted_by,
        reversal_of_id=entry.reversal_of_id,
        reversed_by_id=entry.reversed_by_id,
        is_reversed=bool(entry.reversed_by_id is not None),
        reversal_entry_number=reversal_entry_num,
        reversed_entry_number=reversed_entry_num,
        lines=lines_res,
        total_debit=tot_debit,
        total_credit=tot_credit,
        is_balanced=bool(tot_debit == tot_credit and tot_debit > 0),
        created_at=entry.created_at,
        updated_at=entry.updated_at,
    )


def generate_next_entry_number(db: Session, company_id: uuid.UUID, year: int) -> str:
    """Generates sequential entry numbers like JE-2026-0001 per company."""
    prefix = f"JE-{year}-"
    stmt = (
        select(JournalEntry.entry_number)
        .where(
            JournalEntry.company_id == company_id,
            JournalEntry.entry_number.like(f"{prefix}%")
        )
        .order_by(JournalEntry.entry_number.desc())
        .limit(1)
    )
    last_num_str = db.execute(stmt).scalar_one_or_none()
    if last_num_str:
        try:
            seq_part = last_num_str.replace(prefix, "")
            seq = int(seq_part) + 1
            return f"{prefix}{seq:04d}"
        except ValueError:
            pass

    # Count fallback
    count = db.execute(
        select(func.count(JournalEntry.id)).where(JournalEntry.company_id == company_id)
    ).scalar() or 0
    return f"{prefix}{count + 1:04d}"


def create_journal_entry(
    db: Session,
    company_id: uuid.UUID,
    entry_in: JournalEntryCreate,
) -> JournalEntryResponse:
    """Create a new journal entry in DRAFT or POSTED state with multi-line items."""
    # 1. Resolve Entry Number
    if entry_in.entry_number and entry_in.entry_number.strip():
        entry_number = entry_in.entry_number.strip()
        # Check uniqueness per company
        existing = db.execute(
            select(JournalEntry).where(
                JournalEntry.company_id == company_id,
                JournalEntry.entry_number == entry_number
            )
        ).scalar_one_or_none()
        if existing:
            raise JournalServiceError(f"Journal entry number '{entry_number}' already exists.")
    else:
        entry_number = generate_next_entry_number(db, company_id, entry_in.date.year)

    # 2. Validate all accounts exist and belong to company
    account_ids = [line_in.account_id for line_in in entry_in.lines]
    if account_ids:
        existing_accounts = db.execute(
            select(Account).where(Account.id.in_(account_ids), Account.company_id == company_id)
        ).scalars().all()
        existing_ids = {a.id for a in existing_accounts}
        for line_in in entry_in.lines:
            if line_in.account_id not in existing_ids:
                raise AccountPostingValidationError(
                    f"Account with ID '{line_in.account_id}' does not exist or does not belong to this company."
                )

    # 3. Instantiate Journal Entry
    entry = JournalEntry(
        company_id=company_id,
        entry_number=entry_number,
        date=entry_in.date,
        description=entry_in.description.strip(),
        reference=entry_in.reference.strip() if entry_in.reference else None,
        status=JournalEntryStatus.DRAFT,
    )
    db.add(entry)
    db.flush()

    # 4. Add lines
    line_num = 1
    for line_in in entry_in.lines:
        line = JournalLine(
            journal_entry_id=entry.id,
            account_id=line_in.account_id,
            line_number=line_num,
            description=line_in.description.strip() if line_in.description else None,
            debit=line_in.debit,
            credit=line_in.credit,
        )
        db.add(line)
        line_num += 1

    db.flush()

    # 4. If auto_post requested, run posting engine
    if entry_in.auto_post:
        _execute_posting(db, entry, company_id, posted_by="Authorized Accountant")
    else:
        db.commit()

    db.refresh(entry)
    return _format_entry_response(entry, db)


def get_journal_entry(
    db: Session,
    company_id: uuid.UUID,
    entry_id: uuid.UUID,
) -> JournalEntryResponse:
    """Retrieve journal entry details with company isolation."""
    stmt = (
        select(JournalEntry)
        .where(JournalEntry.id == entry_id, JournalEntry.company_id == company_id)
    )
    entry = db.execute(stmt).scalar_one_or_none()
    if not entry:
        raise JournalNotFoundError(f"Journal entry {entry_id} not found.")
    return _format_entry_response(entry, db)


def list_journal_entries(
    db: Session,
    company_id: uuid.UUID,
    status_filter: Optional[JournalEntryStatus] = None,
    search: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> List[JournalEntryResponse]:
    """List and filter journal entries with company isolation."""
    stmt = (
        select(JournalEntry)
        .where(JournalEntry.company_id == company_id)
    )

    if status_filter:
        stmt = stmt.where(JournalEntry.status == status_filter)

    if start_date:
        stmt = stmt.where(JournalEntry.date >= start_date)

    if end_date:
        stmt = stmt.where(JournalEntry.date <= end_date)

    if search and search.strip():
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                JournalEntry.entry_number.ilike(term),
                JournalEntry.description.ilike(term),
                JournalEntry.reference.ilike(term),
            )
        )

    stmt = stmt.order_by(JournalEntry.date.desc(), JournalEntry.entry_number.desc())
    entries = db.execute(stmt).scalars().all()
    return [_format_entry_response(e, db) for e in entries]


def update_journal_entry(
    db: Session,
    company_id: uuid.UUID,
    entry_id: uuid.UUID,
    entry_in: JournalEntryUpdate,
) -> JournalEntryResponse:
    """Edit draft journal entry. Rejects changes if already posted or void."""
    entry = db.execute(
        select(JournalEntry).where(
            JournalEntry.id == entry_id,
            JournalEntry.company_id == company_id
        )
    ).scalar_one_or_none()

    if not entry:
        raise JournalNotFoundError(f"Journal entry {entry_id} not found.")

    # IMMUTABILITY RULE
    if entry.status != JournalEntryStatus.DRAFT:
        raise JournalImmutableError(
            f"Cannot modify entry '{entry.entry_number}' because it is {entry.status.value}. "
            f"Posted journal entries are immutable. To correct posted entries, issue a reversal entry."
        )

    if entry_in.date is not None:
        entry.date = entry_in.date

    if entry_in.description is not None:
        entry.description = entry_in.description.strip()

    if entry_in.reference is not None:
        entry.reference = entry_in.reference.strip() if entry_in.reference else None

    # Replace lines if provided
    if entry_in.lines is not None:
        # Delete existing lines
        for line in list(entry.lines):
            db.delete(line)
        db.flush()

        line_num = 1
        for line_in in entry_in.lines:
            new_line = JournalLine(
                journal_entry_id=entry.id,
                account_id=line_in.account_id,
                line_number=line_num,
                description=line_in.description.strip() if line_in.description else None,
                debit=line_in.debit,
                credit=line_in.credit,
            )
            db.add(new_line)
            line_num += 1

    db.commit()
    db.refresh(entry)
    return _format_entry_response(entry, db)


def delete_journal_entry(
    db: Session,
    company_id: uuid.UUID,
    entry_id: uuid.UUID,
) -> None:
    """Delete draft journal entry. Rejects deletion if posted or void."""
    entry = db.execute(
        select(JournalEntry).where(
            JournalEntry.id == entry_id,
            JournalEntry.company_id == company_id
        )
    ).scalar_one_or_none()

    if not entry:
        raise JournalNotFoundError(f"Journal entry {entry_id} not found.")

    if entry.status != JournalEntryStatus.DRAFT:
        raise JournalImmutableError(
            f"Cannot delete entry '{entry.entry_number}' because it is {entry.status.value}. "
            f"Posted journal entries are immutable."
        )

    db.delete(entry)
    db.commit()


def _execute_posting(
    db: Session,
    entry: JournalEntry,
    company_id: uuid.UUID,
    posted_by: str = "Authorized Accountant",
) -> None:
    """
    Core Posting Engine:
    Validates double-entry rules, active/postable status of accounts,
    and transitions entry from DRAFT to POSTED.
    """
    # 1. Status Check
    if entry.status == JournalEntryStatus.POSTED:
        raise DuplicatePostingError(
            f"Journal entry '{entry.entry_number}' is already POSTED."
        )

    # 2. Line Count Check: At least two lines required
    if len(entry.lines) < 2:
        raise UnbalancedJournalError(
            f"A valid journal entry requires at least two lines (found {len(entry.lines)})."
        )

    # 3. Account Validation: Active, Postable, Company Ownership
    account_ids = [l.account_id for l in entry.lines]
    accounts = db.execute(
        select(Account).where(Account.id.in_(account_ids))
    ).scalars().all()
    acct_map = {a.id: a for a in accounts}

    total_debit = Decimal("0.0000")
    total_credit = Decimal("0.0000")

    for line in entry.lines:
        acct = acct_map.get(line.account_id)
        if not acct:
            raise AccountPostingValidationError(
                f"Account with ID '{line.account_id}' does not exist."
            )

        # Cross-company ownership check
        if acct.company_id != company_id:
            raise AccountPostingValidationError(
                f"Cross-company violation: Account '{acct.code} - {acct.name}' belongs to another company."
            )

        # Inactive account check
        if not acct.is_active:
            raise AccountPostingValidationError(
                f"Cannot post to inactive account '{acct.code} - {acct.name}'. "
                f"Activate the account in the Chart of Accounts first."
            )

        # Non-postable header group check
        if not acct.is_postable:
            raise AccountPostingValidationError(
                f"Account '{acct.code} - {acct.name}' is a summary header group. "
                f"Transactions can only be posted to directly postable sub-accounts."
            )

        # Monetary precision & non-negative check
        if line.debit < 0 or line.credit < 0:
            raise UnbalancedJournalError("Negative debit or credit amounts are prohibited.")

        if line.debit == 0 and line.credit == 0:
            raise UnbalancedJournalError(f"Line for account '{acct.code}' has zero debit and zero credit.")

        if line.debit > 0 and line.credit > 0:
            raise UnbalancedJournalError(
                f"Line for account '{acct.code}' cannot have both debit ({line.debit}) and credit ({line.credit})."
            )

        total_debit += line.debit
        total_credit += line.credit

    # 4. Double-Entry Balance Check: Total Debits == Total Credits
    if total_debit != total_credit:
        raise UnbalancedJournalError(
            f"Unbalanced journal entry: Total Debit (${total_debit}) does not equal Total Credit (${total_credit}). "
            f"Difference: ${abs(total_debit - total_credit)}"
        )

    # 5. Total Debit > 0 check
    if total_debit <= 0:
        raise UnbalancedJournalError("Total transaction debit must be greater than zero.")

    # 6. Apply Posting Updates
    entry.status = JournalEntryStatus.POSTED
    entry.posted_at = datetime.now(timezone.utc)
    entry.posted_by = posted_by
    db.commit()


def post_journal_entry(
    db: Session,
    company_id: uuid.UUID,
    entry_id: uuid.UUID,
    posted_by: str = "Authorized Accountant",
) -> JournalEntryResponse:
    """
    POST /journal-entries/{id}/post
    Locks the journal row during posting and executes posting validations atomically.
    """
    # PostgreSQL Row Lock using with_for_update() to prevent race conditions & duplicate posts
    stmt = (
        select(JournalEntry)
        .where(JournalEntry.id == entry_id, JournalEntry.company_id == company_id)
        .with_for_update()
    )
    entry = db.execute(stmt).scalar_one_or_none()

    if not entry:
        raise JournalNotFoundError(f"Journal entry {entry_id} not found.")

    _execute_posting(db, entry, company_id, posted_by)
    db.refresh(entry)
    return _format_entry_response(entry, db)


def reverse_journal_entry(
    db: Session,
    company_id: uuid.UUID,
    entry_id: uuid.UUID,
    reversal_date: Optional[date] = None,
    reversal_description: Optional[str] = None,
    posted_by: str = "Authorized Accountant",
) -> JournalEntryResponse:
    """
    POST /journal-entries/{id}/reverse
    Creates a new POSTED journal entry with swapped debits & credits,
    preserving immutable audit history and preventing duplicate reversals.
    """
    # 1. Lock original entry
    stmt = (
        select(JournalEntry)
        .where(JournalEntry.id == entry_id, JournalEntry.company_id == company_id)
        .with_for_update()
    )
    original = db.execute(stmt).scalar_one_or_none()

    if not original:
        raise JournalNotFoundError(f"Journal entry {entry_id} not found.")

    # 2. Must be POSTED to be reversed
    if original.status != JournalEntryStatus.POSTED:
        raise JournalServiceError(
            f"Only POSTED journal entries can be reversed. Entry '{original.entry_number}' is {original.status.value}."
        )

    # 3. Prevent duplicate reversals
    if original.reversed_by_id is not None:
        rev_entry = db.get(JournalEntry, original.reversed_by_id)
        rev_num = rev_entry.entry_number if rev_entry else str(original.reversed_by_id)
        raise DuplicateReversalError(
            f"Journal entry '{original.entry_number}' has already been reversed by entry '{rev_num}'."
        )

    # 4. Generate reversal details
    rev_date = reversal_date or date.today()
    rev_entry_num = f"REV-{original.entry_number}"
    # Verify unique entry number; if already exists, append suffix
    existing = db.execute(
        select(JournalEntry).where(
            JournalEntry.company_id == company_id,
            JournalEntry.entry_number == rev_entry_num
        )
    ).scalar_one_or_none()
    if existing:
        rev_entry_num = f"{rev_entry_num}-{int(datetime.now(timezone.utc).timestamp())}"

    rev_desc = (
        reversal_description.strip()
        if reversal_description and reversal_description.strip()
        else f"Reversal of {original.entry_number}: {original.description}"
    )

    # 5. Create new reversal JournalEntry
    reversal_entry = JournalEntry(
        company_id=company_id,
        entry_number=rev_entry_num,
        date=rev_date,
        description=rev_desc,
        reference=f"Reversal of {original.entry_number}",
        status=JournalEntryStatus.POSTED,
        posted_at=datetime.now(timezone.utc),
        posted_by=posted_by,
        reversal_of_id=original.id,
    )
    db.add(reversal_entry)
    db.flush()

    # 6. Add lines with SWAPPED debits and credits
    line_num = 1
    for orig_line in sorted(original.lines, key=lambda l: l.line_number):
        swapped_line = JournalLine(
            journal_entry_id=reversal_entry.id,
            account_id=orig_line.account_id,
            line_number=line_num,
            description=f"Reversal: {orig_line.description}" if orig_line.description else "Reversal entry line",
            debit=orig_line.credit,   # SWAPPED
            credit=orig_line.debit,   # SWAPPED
        )
        db.add(swapped_line)
        line_num += 1

    # 7. Link original entry to this reversal entry
    original.reversed_by_id = reversal_entry.id

    db.commit()
    db.refresh(reversal_entry)
    return _format_entry_response(reversal_entry, db)
