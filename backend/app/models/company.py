import uuid
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import String, Integer, Numeric, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin

class Company(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    legal_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    fiscal_year_start_month: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    fiscal_year_start_day: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    tax_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC", nullable=False)

    # Multi-country international configuration
    country: Mapped[str] = mapped_column(String(2), default="US", nullable=False)
    date_format: Mapped[str] = mapped_column(String(20), default="MM/DD/YYYY", nullable=False)
    number_format: Mapped[str] = mapped_column(String(30), default="STANDARD", nullable=False)
    accounting_framework: Mapped[str] = mapped_column(String(50), default="US_GAAP", nullable=False)
    industry: Mapped[str] = mapped_column(String(50), default="SAAS_TECH", nullable=False)

    # Tax configuration foundation
    tax_label: Mapped[Optional[str]] = mapped_column(String(50), default="Tax", nullable=True)
    tax_rate: Mapped[Optional[Decimal]] = mapped_column(Numeric(6, 2), default=Decimal("0.00"), nullable=True)
    tax_is_inclusive: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    accounts: Mapped[List["Account"]] = relationship(
        "Account",
        back_populates="company",
        cascade="all, delete-orphan",
        order_by="Account.code"
    )
    journal_entries: Mapped[List["JournalEntry"]] = relationship(
        "JournalEntry",
        back_populates="company",
        cascade="all, delete-orphan"
    )
