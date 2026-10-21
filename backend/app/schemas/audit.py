import uuid
from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict, Field
from app.models.audit import AuditSeverity, FindingStatus, AuditFindingType


class AuditScanRequest(BaseModel):
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    rules_enabled: Optional[List[str]] = None
    duplicate_window_days: int = 3
    large_amount_iqr_multiplier: float = 2.5
    min_history_threshold: int = 4


class AuditFindingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    scan_id: Optional[uuid.UUID] = None
    journal_entry_id: uuid.UUID
    entry_number: Optional[str] = None
    entry_date: Optional[date] = None
    entry_description: Optional[str] = None
    entry_reference: Optional[str] = None
    finding_type: AuditFindingType
    severity: AuditSeverity
    rule_code: str
    title: str
    explanation: str
    evidence_json: Dict[str, Any]
    affected_accounts: List[str]
    transaction_amount: Decimal
    status: FindingStatus
    review_notes: Optional[str] = None
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class AuditFindingUpdate(BaseModel):
    status: FindingStatus
    review_notes: Optional[str] = None
    reviewed_by: Optional[str] = None


class AuditReviewHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    finding_id: uuid.UUID
    previous_status: str
    new_status: str
    reviewer_reference: Optional[str] = None
    review_notes: Optional[str] = None
    created_at: datetime


class AuditScanSummary(BaseModel):
    scan_id: uuid.UUID
    company_id: uuid.UUID
    scanned_at: datetime
    total_entries_scanned: int
    total_findings_detected: int
    severity_breakdown: Dict[str, int]
    type_breakdown: Dict[str, int]
    findings: List[AuditFindingResponse]


class AuditKPIsResponse(BaseModel):
    total_findings: int
    unreviewed_count: int
    under_review_count: int
    confirmed_issues_count: int
    dismissed_count: int
    resolved_count: int
    high_severity_count: int
    medium_severity_count: int
    low_severity_count: int
    potential_exposure_amount: Decimal
    currency: str
    last_scan_date: Optional[datetime] = None


class AuditFilterParams(BaseModel):
    severity: Optional[AuditSeverity] = None
    finding_type: Optional[AuditFindingType] = None
    status: Optional[FindingStatus] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    account_code: Optional[str] = None

