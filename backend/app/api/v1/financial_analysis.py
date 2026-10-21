import uuid
from datetime import date, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company
from app.models.company import Company
from app.schemas.financial_analysis import (
    FinancialRatioReport,
    FinancialAnalysisSummaryReport,
    FinancialTrendsReport,
    PeriodComparisonReport,
)
from app.services import financial_analysis_service, report_service

router = APIRouter(prefix="/analysis", tags=["Financial Analysis"])


@router.get("/ratios", response_model=FinancialRatioReport)
def get_financial_ratios(
    as_of_date: Optional[date] = Query(None, description="As-of date for financial ratios calculation"),
    period_start: Optional[date] = Query(None, description="Start date of income/flow period"),
    period_end: Optional[date] = Query(None, description="End date of income/flow period"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Generate comprehensive financial ratios across Liquidity, Profitability,
    Solvency, and Efficiency categories with safe division and status labels.
    """
    try:
        return financial_analysis_service.get_financial_ratios(
            db=db,
            company=company,
            as_of_date=as_of_date,
            period_start=period_start,
            period_end=period_end,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate financial ratios: {str(e)}",
        )


@router.get("/summary", response_model=FinancialAnalysisSummaryReport)
def get_financial_analysis_summary(
    start_date: Optional[date] = Query(None, description="Reporting period start date"),
    end_date: Optional[date] = Query(None, description="Reporting period end date"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Generate an executive financial analysis summary with live KPIs,
    rule-based health indicators, ratio breakdowns, and trend snapshots.
    """
    try:
        return financial_analysis_service.get_financial_analysis_summary(
            db=db,
            company=company,
            start_date=start_date,
            end_date=end_date,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate analysis summary: {str(e)}",
        )


@router.get("/trends", response_model=FinancialTrendsReport)
def get_financial_trends(
    months: int = Query(6, ge=2, le=24, description="Number of monthly data points to project (2 to 24)"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Generate chronological monthly financial trend points for performance charts
    (Revenue, Expenses, Net Income, Assets, Liabilities, and Equity).
    """
    try:
        return financial_analysis_service.get_financial_trends(
            db=db,
            company=company,
            months=months,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate trend data: {str(e)}",
        )


@router.get("/comparison", response_model=PeriodComparisonReport)
def get_period_comparison(
    current_start: Optional[date] = Query(None, description="Current period start date"),
    current_end: Optional[date] = Query(None, description="Current period end date"),
    previous_start: Optional[date] = Query(None, description="Previous period start date"),
    previous_end: Optional[date] = Query(None, description="Previous period end date"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Generate comparative financial metrics between two accounting periods,
    respecting income statement flows and balance sheet point-in-time snapshots.
    """
    # Supply defaults if not provided (e.g. Current Month vs Previous Month)
    today = date.today()
    if current_end is None:
        current_end = today
    if current_start is None:
        current_start = report_service._get_fiscal_year_start(current_end, company.fiscal_year_start_month)

    duration_days = (current_end - current_start).days
    if previous_end is None:
        previous_end = current_start - timedelta(days=1)
    if previous_start is None:
        previous_start = previous_end - timedelta(days=duration_days)

    try:
        return financial_analysis_service.get_period_comparison(
            db=db,
            company=company,
            current_start=current_start,
            current_end=current_end,
            previous_start=previous_start,
            previous_end=previous_end,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate period comparison: {str(e)}",
        )

