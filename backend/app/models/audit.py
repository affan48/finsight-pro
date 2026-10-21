import enum
import uuid
from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List, Dict, Any
from sqlalchemy import (
    String, DateTime, Date, Text, ForeignKey, Integer,
    Numeric, JSON, Enum as SQLEnum, Index
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class AuditSeverity(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class FindingStatus(str, enum.Enum):
    REQUIRES_REVIEW = "REQUIRES_REVIEW"
    UNDER_REVIEW = "UNDER_REVIEW"
    CONFIRMED_ISSUE = "CONFIRMED_ISSUE"
    DISMISSED = "DISMISSED"
    RESOLVED = "RESOLVED"


class AuditFindingType(str, enum.Enum):
    POTENTIAL_DUPLICATE = "POTENTIAL_DUPLICATE"
    UNUSUAL_AMOUNT = "UNUSUAL_AMOUNT"
    UNUSUAL_FREQUENCY = "UNUSUAL_FREQUENCY"
    ROUND_AMOUNT = "ROUND_AMOUNT"
    UNUSUAL_REVERSAL = "UNUSUAL_REVERSAL"
    PERIOD_END_CONCENTRATION = "PERIOD_END_CONCENTRATION"
    ACCOUNT_COMBINATION = "ACCOUNT_COMBINATION"


class AuditScan(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "audit_scans"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    total_entries_scanned: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_findings_detected: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    scan_parameters: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="COMPLETED", nullable=False)

    # Relationships
    findings: Mapped[List["AuditFinding"]] = relationship(
        "AuditFinding",
        back_populates="scan",
        cascade="all, delete-orphan"
    )


class AuditFinding(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "audit_findings"
    __table_args__ = (
        Index("ix_audit_findings_company_status", "company_id", "status"),
        Index("ix_audit_findings_company_severity", "company_id", "severity"),
    )

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    scan_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("audit_scans.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    journal_entry_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("journal_entries.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    finding_type: Mapped[AuditFindingType] = mapped_column(
        SQLEnum(AuditFindingType, native_enum=False, length=50),
        nullable=False,
        index=True
    )
    severity: Mapped[AuditSeverity] = mapped_column(
        SQLEnum(AuditSeverity, native_enum=False, length=20),
        default=AuditSeverity.MEDIUM,
        nullable=False,
        index=True
    )
    rule_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)

    # Rich explainable evidence (supporting journal entries, statistics, historical median, IQR)
    evidence_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    affected_accounts: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    transaction_amount: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=Decimal("0.0000"), nullable=False)

    # Review workflow
    status: Mapped[FindingStatus] = mapped_column(
        SQLEnum(FindingStatus, native_enum=False, length=30),
        default=FindingStatus.REQUIRES_REVIEW,
        nullable=False,
        index=True
    )
    review_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    scan: Mapped[Optional["AuditScan"]] = relationship("AuditScan", back_populates="findings")
    journal_entry: Mapped["JournalEntry"] = relationship("JournalEntry")
    review_history: Mapped[List["AuditReviewHistory"]] = relationship(
        "AuditReviewHistory",
        back_populates="finding",
        cascade="all, delete-orphan",
        order_by="AuditReviewHistory.created_at.desc()"
    )


class AuditReviewHistory(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "audit_review_history"

    finding_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("audit_findings.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    previous_status: Mapped[str] = mapped_column(String(30), nullable=False)
    new_status: Mapped[str] = mapped_column(String(30), nullable=False)
    reviewer_reference: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    review_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(),
        nullable=False
    )

    finding: Mapped["AuditFinding"] = relationship("AuditFinding", back_populates="review_history")


class SimulationScenario(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "simulation_scenarios"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    scenario_name: Mapped[str] = mapped_column(String(200), nullable=False)
    scenario_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    reporting_date: Mapped[date] = mapped_column(Date, nullable=False)
    input_parameters: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    result_summary: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    is_saved: Mapped[bool] = mapped_column(default=True, nullable=False)

