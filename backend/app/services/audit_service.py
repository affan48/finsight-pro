"""
FinSight Pro — Audit Service (LedgerLens Smart Audit Management)
Coordinates audit scans, findings persistence, review status transitions,
audit trail history, and KPI exposure metrics.
"""
import uuid
from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any, Tuple
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import Session
from app.models.company import Company
from app.models.journal import JournalEntry, JournalEntryStatus
from app.models.audit import (
    AuditScan,
    AuditFinding,
    AuditReviewHistory,
    AuditSeverity,
    FindingStatus,
    AuditFindingType,
)
from app.services.anomaly_detection_service import anomaly_service


def run_audit_scan(
    db: Session,
    company: Company,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    duplicate_window_days: int = 3,
    min_history_threshold: int = 4,
    iqr_multiplier: float = 2.5,
) -> AuditScan:
    """
    Executes a comprehensive audit scan across all posted journal entries for the company,
    persisting findings and scan statistics.
    """
    # 1. Count entries eligible for scan
    entries_count_stmt = select(func.count(JournalEntry.id)).where(
        JournalEntry.company_id == company.id,
        JournalEntry.status == JournalEntryStatus.POSTED,
    )
    if date_from:
        entries_count_stmt = entries_count_stmt.where(JournalEntry.date >= date_from)
    if date_to:
        entries_count_stmt = entries_count_stmt.where(JournalEntry.date <= date_to)
    total_entries = db.execute(entries_count_stmt).scalar() or 0

    # 2. Run detection layers
    results = anomaly_service.run_all_layers(
        db, company,
        date_from=date_from,
        date_to=date_to,
        duplicate_window_days=duplicate_window_days,
        min_history_threshold=min_history_threshold,
        iqr_multiplier=iqr_multiplier,
    )
    raw_findings = results["findings"]

    # 3. Create AuditScan record
    scan = AuditScan(
        company_id=company.id,
        total_entries_scanned=total_entries,
        total_findings_detected=len(raw_findings),
        scan_parameters={
            "date_from": str(date_from) if date_from else None,
            "date_to": str(date_to) if date_to else None,
            "duplicate_window_days": duplicate_window_days,
            "min_history_threshold": min_history_threshold,
            "iqr_multiplier": iqr_multiplier,
            "layer_breakdown": results["layer_breakdown"],
            "ml_status": results["ml_status"],
        },
        status="COMPLETED",
    )
    db.add(scan)
    db.flush()

    # 4. Save findings to DB (deduplicate against existing open findings for the same entry + rule)
    existing_open_findings = db.execute(
        select(AuditFinding.journal_entry_id, AuditFinding.rule_code).where(
            AuditFinding.company_id == company.id,
            AuditFinding.status.in_([FindingStatus.REQUIRES_REVIEW, FindingStatus.UNDER_REVIEW])
        )
    ).all()
    open_keys = {(r[0], r[1]) for r in existing_open_findings}

    for f in raw_findings:
        entry_id = f["journal_entry_id"]
        rule_code = f["rule_code"]
        if (entry_id, rule_code) in open_keys:
            continue

        finding = AuditFinding(
            company_id=company.id,
            scan_id=scan.id,
            journal_entry_id=entry_id,
            finding_type=f["finding_type"],
            severity=f["severity"],
            rule_code=rule_code,
            title=f["title"],
            explanation=f["explanation"],
            evidence_json=f["evidence_json"],
            affected_accounts=f["affected_accounts"],
            transaction_amount=f["transaction_amount"],
            status=FindingStatus.REQUIRES_REVIEW,
        )
        db.add(finding)
        open_keys.add((entry_id, rule_code))

    db.commit()
    db.refresh(scan)
    return scan


def get_audit_findings(
    db: Session,
    company_id: uuid.UUID,
    severity: Optional[AuditSeverity] = None,
    finding_type: Optional[AuditFindingType] = None,
    status: Optional[FindingStatus] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    account_code: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Tuple[List[Dict[str, Any]], int]:
    """
    Retrieves filtered audit findings for a specific company with journal entry metadata.
    """
    stmt = (
        select(AuditFinding, JournalEntry)
        .join(JournalEntry, AuditFinding.journal_entry_id == JournalEntry.id)
        .where(AuditFinding.company_id == company_id)
    )

    if severity:
        stmt = stmt.where(AuditFinding.severity == severity)
    if finding_type:
        stmt = stmt.where(AuditFinding.finding_type == finding_type)
    if status:
        stmt = stmt.where(AuditFinding.status == status)
    if date_from:
        stmt = stmt.where(JournalEntry.date >= date_from)
    if date_to:
        stmt = stmt.where(JournalEntry.date <= date_to)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_count = db.execute(count_stmt).scalar() or 0

    stmt = stmt.order_by(AuditFinding.created_at.desc()).limit(limit).offset(offset)
    results = db.execute(stmt).all()

    items = []
    for finding, entry in results:
        # Filter by account_code in Python if specified
        if account_code and account_code not in finding.affected_accounts:
            continue

        items.append({
            "id": finding.id,
            "company_id": finding.company_id,
            "scan_id": finding.scan_id,
            "journal_entry_id": finding.journal_entry_id,
            "entry_number": entry.entry_number,
            "entry_date": entry.date,
            "entry_description": entry.description,
            "entry_reference": entry.reference,
            "finding_type": finding.finding_type,
            "severity": finding.severity,
            "rule_code": finding.rule_code,
            "title": finding.title,
            "explanation": finding.explanation,
            "evidence_json": finding.evidence_json,
            "affected_accounts": finding.affected_accounts,
            "transaction_amount": finding.transaction_amount,
            "status": finding.status,
            "review_notes": finding.review_notes,
            "reviewed_by": finding.reviewed_by,
            "reviewed_at": finding.reviewed_at,
            "created_at": finding.created_at,
            "updated_at": finding.updated_at,
        })

    return items, total_count


def get_finding_by_id(db: Session, company_id: uuid.UUID, finding_id: uuid.UUID) -> Optional[Dict[str, Any]]:
    """
    Retrieves full details of a single finding including review history and journal details.
    """
    stmt = (
        select(AuditFinding, JournalEntry)
        .join(JournalEntry, AuditFinding.journal_entry_id == JournalEntry.id)
        .where(
            AuditFinding.id == finding_id,
            AuditFinding.company_id == company_id,
        )
    )
    res = db.execute(stmt).first()
    if not res:
        return None
    finding, entry = res

    # Fetch review history
    history = db.execute(
        select(AuditReviewHistory)
        .where(AuditReviewHistory.finding_id == finding_id)
        .order_by(AuditReviewHistory.created_at.desc())
    ).scalars().all()

    return {
        "id": finding.id,
        "company_id": finding.company_id,
        "scan_id": finding.scan_id,
        "journal_entry_id": finding.journal_entry_id,
        "entry_number": entry.entry_number,
        "entry_date": entry.date,
        "entry_description": entry.description,
        "entry_reference": entry.reference,
        "finding_type": finding.finding_type,
        "severity": finding.severity,
        "rule_code": finding.rule_code,
        "title": finding.title,
        "explanation": finding.explanation,
        "evidence_json": finding.evidence_json,
        "affected_accounts": finding.affected_accounts,
        "transaction_amount": finding.transaction_amount,
        "status": finding.status,
        "review_notes": finding.review_notes,
        "reviewed_by": finding.reviewed_by,
        "reviewed_at": finding.reviewed_at,
        "created_at": finding.created_at,
        "updated_at": finding.updated_at,
        "review_history": [
            {
                "id": h.id,
                "finding_id": h.finding_id,
                "previous_status": h.previous_status,
                "new_status": h.new_status,
                "reviewer_reference": h.reviewer_reference,
                "review_notes": h.review_notes,
                "created_at": h.created_at,
            }
            for h in history
        ],
    }


def update_finding_status(
    db: Session,
    company_id: uuid.UUID,
    finding_id: uuid.UUID,
    new_status: FindingStatus,
    review_notes: Optional[str] = None,
    reviewed_by: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Updates the review status of an audit finding and appends an immutable audit review history record.
    Never alters or deletes the underlying journal entry.
    """
    finding = db.execute(
        select(AuditFinding).where(
            AuditFinding.id == finding_id,
            AuditFinding.company_id == company_id,
        )
    ).scalar_one_or_none()

    if not finding:
        raise ValueError(f"Audit finding '{finding_id}' not found for company.")

    previous_status = finding.status.value

    # Update finding
    finding.status = new_status
    if review_notes:
        finding.review_notes = review_notes
    if reviewed_by:
        finding.reviewed_by = reviewed_by
    finding.reviewed_at = datetime.now()

    # Append history record
    history_entry = AuditReviewHistory(
        finding_id=finding.id,
        previous_status=previous_status,
        new_status=new_status.value,
        reviewer_reference=reviewed_by or "Current Auditor",
        review_notes=review_notes,
    )
    db.add(history_entry)
    db.commit()

    return get_finding_by_id(db, company_id, finding_id)


def get_audit_kpis(db: Session, company: Company) -> Dict[str, Any]:
    """
    Calculates executive audit overview KPIs including financial exposure under review.
    """
    findings = db.execute(
        select(AuditFinding).where(AuditFinding.company_id == company.id)
    ).scalars().all()

    total = len(findings)
    unreviewed = sum(1 for f in findings if f.status == FindingStatus.REQUIRES_REVIEW)
    under_review = sum(1 for f in findings if f.status == FindingStatus.UNDER_REVIEW)
    confirmed = sum(1 for f in findings if f.status == FindingStatus.CONFIRMED_ISSUE)
    dismissed = sum(1 for f in findings if f.status == FindingStatus.DISMISSED)
    resolved = sum(1 for f in findings if f.status == FindingStatus.RESOLVED)

    high = sum(1 for f in findings if f.severity == AuditSeverity.HIGH)
    medium = sum(1 for f in findings if f.severity == AuditSeverity.MEDIUM)
    low = sum(1 for f in findings if f.severity == AuditSeverity.LOW)

    # Exposure: sum of transaction amounts for unreviewed or under review findings
    exposure = sum(
        (f.transaction_amount for f in findings if f.status in (FindingStatus.REQUIRES_REVIEW, FindingStatus.UNDER_REVIEW)),
        Decimal("0.0000")
    )

    last_scan = db.execute(
        select(AuditScan.created_at)
        .where(AuditScan.company_id == company.id)
        .order_by(AuditScan.created_at.desc())
    ).scalar_one_or_none()

    return {
        "total_findings": total,
        "unreviewed_count": unreviewed,
        "under_review_count": under_review,
        "confirmed_issues_count": confirmed,
        "dismissed_count": dismissed,
        "resolved_count": resolved,
        "high_severity_count": high,
        "medium_severity_count": medium,
        "low_severity_count": low,
        "potential_exposure_amount": exposure,
        "currency": company.currency,
        "last_scan_date": last_scan,
    }
