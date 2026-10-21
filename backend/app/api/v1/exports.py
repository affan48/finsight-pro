from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company
from app.models.company import Company
from app.services import report_service, financial_analysis_service, export_service

router = APIRouter(prefix="/exports", tags=["Financial Exports"])

PDF_MEDIA_TYPE = "application/pdf"
EXCEL_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


# ==============================================================================
# 1. TRIAL BALANCE EXPORTS
# ==============================================================================

@router.get("/trial-balance/pdf")
def export_trial_balance_pdf(
    as_of_date: Optional[date] = Query(None, description="As-of date for trial balance"),
    include_zero_balances: bool = Query(False, description="Include zero-balance accounts"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """Export Trial Balance report to high-resolution professional PDF."""
    try:
        report = report_service.get_trial_balance(
            db=db,
            company=company,
            as_of_date=as_of_date,
            include_zero_balances=include_zero_balances,
        )
        pdf_bytes = export_service.export_trial_balance_pdf(report)
        filename = f"Trial_Balance_{report.as_of_date}.pdf"
        return Response(
            content=pdf_bytes,
            media_type=PDF_MEDIA_TYPE,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Trial Balance PDF: {str(e)}",
        )


@router.get("/trial-balance/excel")
def export_trial_balance_excel(
    as_of_date: Optional[date] = Query(None, description="As-of date for trial balance"),
    include_zero_balances: bool = Query(False, description="Include zero-balance accounts"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """Export Trial Balance report to formatted Excel spreadsheet."""
    try:
        report = report_service.get_trial_balance(
            db=db,
            company=company,
            as_of_date=as_of_date,
            include_zero_balances=include_zero_balances,
        )
        excel_bytes = export_service.export_trial_balance_excel(report)
        filename = f"Trial_Balance_{report.as_of_date}.xlsx"
        return Response(
            content=excel_bytes,
            media_type=EXCEL_MEDIA_TYPE,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Trial Balance Excel: {str(e)}",
        )


# ==============================================================================
# 2. INCOME STATEMENT EXPORTS
# ==============================================================================

@router.get("/income-statement/pdf")
def export_income_statement_pdf(
    start_date: Optional[date] = Query(None, description="Start date of period"),
    end_date: Optional[date] = Query(None, description="End date of period"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """Export Income Statement (P&L) to high-resolution professional PDF."""
    try:
        report = report_service.get_income_statement(
            db=db,
            company=company,
            start_date=start_date,
            end_date=end_date,
        )
        pdf_bytes = export_service.export_income_statement_pdf(report)
        filename = f"Income_Statement_{report.start_date}_to_{report.end_date}.pdf"
        return Response(
            content=pdf_bytes,
            media_type=PDF_MEDIA_TYPE,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Income Statement PDF: {str(e)}",
        )


@router.get("/income-statement/excel")
def export_income_statement_excel(
    start_date: Optional[date] = Query(None, description="Start date of period"),
    end_date: Optional[date] = Query(None, description="End date of period"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """Export Income Statement (P&L) to formatted Excel spreadsheet."""
    try:
        report = report_service.get_income_statement(
            db=db,
            company=company,
            start_date=start_date,
            end_date=end_date,
        )
        excel_bytes = export_service.export_income_statement_excel(report)
        filename = f"Income_Statement_{report.start_date}_to_{report.end_date}.xlsx"
        return Response(
            content=excel_bytes,
            media_type=EXCEL_MEDIA_TYPE,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Income Statement Excel: {str(e)}",
        )


# ==============================================================================
# 3. BALANCE SHEET EXPORTS
# ==============================================================================

@router.get("/balance-sheet/pdf")
def export_balance_sheet_pdf(
    as_of_date: Optional[date] = Query(None, description="As-of date for balance sheet"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """Export Balance Sheet to high-resolution professional PDF."""
    try:
        report = report_service.get_balance_sheet(
            db=db,
            company=company,
            as_of_date=as_of_date,
        )
        pdf_bytes = export_service.export_balance_sheet_pdf(report)
        filename = f"Balance_Sheet_{report.as_of_date}.pdf"
        return Response(
            content=pdf_bytes,
            media_type=PDF_MEDIA_TYPE,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Balance Sheet PDF: {str(e)}",
        )


@router.get("/balance-sheet/excel")
def export_balance_sheet_excel(
    as_of_date: Optional[date] = Query(None, description="As-of date for balance sheet"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """Export Balance Sheet to formatted Excel spreadsheet."""
    try:
        report = report_service.get_balance_sheet(
            db=db,
            company=company,
            as_of_date=as_of_date,
        )
        excel_bytes = export_service.export_balance_sheet_excel(report)
        filename = f"Balance_Sheet_{report.as_of_date}.xlsx"
        return Response(
            content=excel_bytes,
            media_type=EXCEL_MEDIA_TYPE,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Balance Sheet Excel: {str(e)}",
        )


# ==============================================================================
# 4. RATIOS EXPORTS
# ==============================================================================

@router.get("/ratios/pdf")
def export_ratios_pdf(
    as_of_date: Optional[date] = Query(None, description="As-of date for ratios"),
    period_start: Optional[date] = Query(None, description="Start date of flow period"),
    period_end: Optional[date] = Query(None, description="End date of flow period"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """Export Financial Ratios Analysis to high-resolution professional PDF."""
    try:
        report = financial_analysis_service.get_financial_ratios(
            db=db,
            company=company,
            as_of_date=as_of_date,
            period_start=period_start,
            period_end=period_end,
        )
        pdf_bytes = export_service.export_ratios_pdf(report)
        filename = f"Financial_Ratios_{report.as_of_date}.pdf"
        return Response(
            content=pdf_bytes,
            media_type=PDF_MEDIA_TYPE,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Financial Ratios PDF: {str(e)}",
        )


@router.get("/ratios/excel")
def export_ratios_excel(
    as_of_date: Optional[date] = Query(None, description="As-of date for ratios"),
    period_start: Optional[date] = Query(None, description="Start date of flow period"),
    period_end: Optional[date] = Query(None, description="End date of flow period"),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """Export Financial Ratios Analysis to formatted Excel spreadsheet."""
    try:
        report = financial_analysis_service.get_financial_ratios(
            db=db,
            company=company,
            as_of_date=as_of_date,
            period_start=period_start,
            period_end=period_end,
        )
        excel_bytes = export_service.export_ratios_excel(report)
        filename = f"Financial_Ratios_{report.as_of_date}.xlsx"
        return Response(
            content=excel_bytes,
            media_type=EXCEL_MEDIA_TYPE,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Financial Ratios Excel: {str(e)}",
        )

