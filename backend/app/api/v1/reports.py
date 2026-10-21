from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company
from app.models.company import Company
from app.schemas.reports import (
    TrialBalanceReport,
    IncomeStatementReport,
    BalanceSheetReport,
)
from app.services import report_service

router = APIRouter(prefix="/reports", tags=["Financial Reports"])


@router.get("/trial-balance", response_model=TrialBalanceReport)
def get_trial_balance_report(
    as_of_date: Optional[date] = Query(None, description="As-of date for trial balance calculations"),
    include_zero_balances: bool = Query(False, description="Whether to include accounts with 0 balance"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Generate an unadjusted Trial Balance report as-of a specific date.
    Strictly aggregates from POSTED journal transactions.
    Calculates debits and credits and verifies accounting equality.
    """
    return report_service.get_trial_balance(
        db=db,
        company=company,
        as_of_date=as_of_date,
        include_zero_balances=include_zero_balances,
    )


@router.get("/income-statement", response_model=IncomeStatementReport)
def get_income_statement_report(
    start_date: Optional[date] = Query(None, description="Start date of reporting period (default: fiscal year start)"),
    end_date: Optional[date] = Query(None, description="End date of reporting period (default: today)"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Generate an Income Statement (Profit & Loss) for a specified date range.
    Aggregates revenues, cost of goods sold, operating expenses, and net profit/loss
    from POSTED journal transactions.
    """
    try:
        return report_service.get_income_statement(
            db=db,
            company=company,
            start_date=start_date,
            end_date=end_date,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/balance-sheet", response_model=BalanceSheetReport)
def get_balance_sheet_report(
    as_of_date: Optional[date] = Query(None, description="As-of date for balance sheet financial position"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Generate a Statement of Financial Position (Balance Sheet) as-of a specific date.
    Enforces the fundamental equation: Assets = Liabilities + Stockholders' Equity.
    Accounts for cumulative unclosed earnings from posted nominal accounts.
    """
    return report_service.get_balance_sheet(
        db=db,
        company=company,
        as_of_date=as_of_date,
    )

