import uuid
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company_id
from app.schemas.ledger import AccountLedgerReport, LedgerAccountSummaryItem
from app.services import ledger_service

router = APIRouter(prefix="/ledger", tags=["General Ledger"])

@router.get("/accounts/{account_id}", response_model=AccountLedgerReport)
def get_account_ledger_statement(
    account_id: uuid.UUID,
    start_date: Optional[date] = Query(None, description="Statement start date for opening balance"),
    end_date: Optional[date] = Query(None, description="Statement end date"),
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """
    Retrieve account-wise General Ledger running balance statement.
    Calculates opening balance, period transactions (from POSTED entries only),
    row-by-row running balances, Dr/Cr indicators, and closing balance.
    """
    try:
        return ledger_service.get_account_ledger(
            db=db,
            company_id=company_id,
            account_id=account_id,
            start_date=start_date,
            end_date=end_date,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get("/summary", response_model=List[LedgerAccountSummaryItem])
def get_ledger_accounts_summary(
    as_of_date: Optional[date] = Query(None, description="Balance as of date"),
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """
    Returns ledger balance summary across all postable Chart of Accounts accounts.
    Derived dynamically from posted journal lines.
    """
    return ledger_service.get_ledger_summary(
        db=db,
        company_id=company_id,
        as_of_date=as_of_date,
    )

