import uuid
from datetime import date
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company
from app.models.company import Company
from app.models.audit import AuditSeverity, FindingStatus, AuditFindingType
from app.schemas.audit import (
    AuditScanRequest,
    AuditScanSummary,
    AuditFindingResponse,
    AuditFindingUpdate,
    AuditKPIsResponse,
)
from app.schemas.simulation import (
    AuditImpactSimulationRequest,
    AuditImpactSimulationResponse,
)
from app.services import audit_service, financial_impact_service

router = APIRouter(prefix="/audit", tags=["Smart Audit (LedgerLens)"])


@router.post("/scan", response_model=Dict[str, Any])
def trigger_audit_scan(
    request: Optional[AuditScanRequest] = None,
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Triggers an automated LedgerLens Smart Audit scan across company's posted journal entries.
    Identifies potential duplicates, statistical outliers, unusual frequencies, round amounts, and period-end concentrations.
    """
    req = request or AuditScanRequest()
    scan = audit_service.run_audit_scan(
        db, company,
        date_from=req.date_from,
        date_to=req.date_to,
        duplicate_window_days=req.duplicate_window_days,
        min_history_threshold=req.min_history_threshold,
        iqr_multiplier=req.large_amount_iqr_multiplier,
    )
    return {
        "scan_id": scan.id,
        "scanned_at": scan.created_at,
        "total_entries_scanned": scan.total_entries_scanned,
        "total_findings_detected": scan.total_findings_detected,
        "parameters": scan.scan_parameters,
        "status": scan.status,
    }


@router.get("/findings", response_model=Dict[str, Any])
def list_findings(
    severity: Optional[AuditSeverity] = None,
    finding_type: Optional[AuditFindingType] = None,
    status: Optional[FindingStatus] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    account_code: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Lists explainable audit findings with filters for severity, type, status, and account code.
    """
    findings, total_count = audit_service.get_audit_findings(
        db, company.id,
        severity=severity,
        finding_type=finding_type,
        status=status,
        date_from=date_from,
        date_to=date_to,
        account_code=account_code,
        limit=limit,
        offset=offset,
    )
    return {
        "items": findings,
        "total": total_count,
        "limit": limit,
        "offset": offset,
    }


@router.get("/findings/{finding_id}", response_model=Dict[str, Any])
def get_finding_detail(
    finding_id: uuid.UUID,
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Retrieves full details of a single finding with historical review notes and supporting evidence.
    """
    finding = audit_service.get_finding_by_id(db, company.id, finding_id)
    if not finding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audit finding '{finding_id}' not found."
        )
    return finding


@router.patch("/findings/{finding_id}", response_model=Dict[str, Any])
def update_finding(
    finding_id: uuid.UUID,
    payload: AuditFindingUpdate,
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Updates the review status of an audit finding (e.g. UNDER_REVIEW, CONFIRMED_ISSUE, DISMISSED, RESOLVED).
    Appends an immutable review history audit record. Never deletes the underlying journal entry.
    """
    try:
        updated = audit_service.update_finding_status(
            db, company.id, finding_id,
            new_status=payload.status,
            review_notes=payload.review_notes,
            reviewed_by=payload.reviewed_by,
        )
        return updated
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/kpis", response_model=AuditKPIsResponse)
def get_audit_kpis(
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Executive overview KPIs: total findings, severity distribution, and estimated financial exposure under review.
    """
    return audit_service.get_audit_kpis(db, company)


@router.post("/impact-simulation", response_model=AuditImpactSimulationResponse)
def simulate_finding_impact(
    request: AuditImpactSimulationRequest,
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Audit-to-Impact Explorer: Simulates the hypothetical balance sheet and net income impact of reversing
    a flagged accounting finding. Zero database mutation.
    """
    try:
        return financial_impact_service.simulate_finding_reversal_impact(
            db, company, request.finding_id, as_of_date=request.reporting_date
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

