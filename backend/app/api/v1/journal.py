import uuid
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company_id
from app.models.journal import JournalEntryStatus
from app.schemas.journal import (
    JournalEntryCreate,
    JournalEntryUpdate,
    JournalEntryResponse,
    JournalEntryPostRequest,
    JournalEntryReverseRequest,
)
from app.services import journal_service
from app.services.journal_service import (
    JournalServiceError,
    JournalNotFoundError,
    JournalImmutableError,
    DuplicatePostingError,
    DuplicateReversalError,
    AccountPostingValidationError,
    UnbalancedJournalError,
)

router = APIRouter(prefix="/journal-entries", tags=["General Journal"])

@router.get("", response_model=List[JournalEntryResponse])
def list_journal_entries(
    status_filter: Optional[JournalEntryStatus] = Query(None, alias="status", description="Filter by status"),
    search: Optional[str] = Query(None, description="Search by entry #, description, or reference"),
    start_date: Optional[date] = Query(None, description="Filter transactions on or after this date"),
    end_date: Optional[date] = Query(None, description="Filter transactions on or before this date"),
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """List and filter journal entries for the active company."""
    return journal_service.list_journal_entries(
        db=db,
        company_id=company_id,
        status_filter=status_filter,
        search=search,
        start_date=start_date,
        end_date=end_date,
    )

@router.post("", response_model=JournalEntryResponse, status_code=status.HTTP_201_CREATED)
def create_journal_entry(
    entry_in: JournalEntryCreate,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """
    Create a new journal entry.
    Defaults to DRAFT status unless auto_post=True is requested.
    """
    try:
        return journal_service.create_journal_entry(
            db=db,
            company_id=company_id,
            entry_in=entry_in,
        )
    except UnbalancedJournalError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except (AccountPostingValidationError, JournalServiceError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/{entry_id}", response_model=JournalEntryResponse)
def get_journal_entry_detail(
    entry_id: uuid.UUID,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """Get single journal entry details with all multi-line debit/credit items."""
    try:
        return journal_service.get_journal_entry(
            db=db,
            company_id=company_id,
            entry_id=entry_id,
        )
    except JournalNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.put("/{entry_id}", response_model=JournalEntryResponse)
def update_draft_journal_entry(
    entry_id: uuid.UUID,
    entry_in: JournalEntryUpdate,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """
    Edit an existing DRAFT journal entry.
    Posted and void entries are immutable and cannot be updated.
    """
    try:
        return journal_service.update_journal_entry(
            db=db,
            company_id=company_id,
            entry_id=entry_id,
            entry_in=entry_in,
        )
    except JournalNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except JournalImmutableError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except JournalServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_draft_journal_entry(
    entry_id: uuid.UUID,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """
    Delete a DRAFT journal entry.
    Posted entries are immutable and cannot be deleted.
    """
    try:
        journal_service.delete_journal_entry(
            db=db,
            company_id=company_id,
            entry_id=entry_id,
        )
        return None
    except JournalNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except JournalImmutableError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except JournalServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/{entry_id}/post", response_model=JournalEntryResponse)
def post_journal_entry(
    entry_id: uuid.UUID,
    post_req: Optional[JournalEntryPostRequest] = None,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """
    POSTING ENGINE:
    Transitions a DRAFT entry to POSTED status.
    Locks row, revalidates double-entry balance and accounts, and stamps posted_at.
    """
    posted_by = post_req.posted_by if post_req and post_req.posted_by else "Authorized Accountant"
    try:
        return journal_service.post_journal_entry(
            db=db,
            company_id=company_id,
            entry_id=entry_id,
            posted_by=posted_by,
        )
    except JournalNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DuplicatePostingError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except (UnbalancedJournalError, AccountPostingValidationError) as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except JournalServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/{entry_id}/reverse", response_model=JournalEntryResponse, status_code=status.HTTP_201_CREATED)
def reverse_journal_entry(
    entry_id: uuid.UUID,
    reverse_req: Optional[JournalEntryReverseRequest] = None,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """
    REVERSAL ENGINE:
    Creates an immutable reversal entry with swapped debits and credits.
    Atomic link prevents duplicate reversal and preserves full audit history.
    """
    rev_date = reverse_req.date if reverse_req else None
    rev_desc = reverse_req.description if reverse_req else None
    posted_by = reverse_req.posted_by if reverse_req and reverse_req.posted_by else "Authorized Accountant"

    try:
        return journal_service.reverse_journal_entry(
            db=db,
            company_id=company_id,
            entry_id=entry_id,
            reversal_date=rev_date,
            reversal_description=rev_desc,
            posted_by=posted_by,
        )
    except JournalNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DuplicateReversalError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except JournalServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
