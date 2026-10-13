import uuid
from datetime import date as dt_date, datetime as dt_datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.models.journal import JournalEntryStatus

class JournalLineBase(BaseModel):
    account_id: uuid.UUID = Field(..., description="ID of the postable account from Chart of Accounts")
    description: Optional[str] = Field(None, max_length=255, description="Narration for this specific debit/credit line")
    debit: Decimal = Field(default=Decimal("0.0000"), ge=0, description="Debit amount (must be >= 0)")
    credit: Decimal = Field(default=Decimal("0.0000"), ge=0, description="Credit amount (must be >= 0)")
    line_number: int = Field(default=1, ge=1, description="Order index of line within journal")

    @model_validator(mode="after")
    def validate_debit_or_credit(self) -> "JournalLineBase":
        # Cannot both be positive
        if self.debit > 0 and self.credit > 0:
            raise ValueError("A single line cannot have both debit and credit amounts.")
        # Zero-value line check
        if self.debit == 0 and self.credit == 0:
            raise ValueError("Each line must specify either a positive debit or credit amount.")
        return self

class JournalLineCreate(JournalLineBase):
    pass

class JournalLineUpdate(BaseModel):
    account_id: Optional[uuid.UUID] = None
    description: Optional[str] = None
    debit: Optional[Decimal] = Field(None, ge=0)
    credit: Optional[Decimal] = Field(None, ge=0)
    line_number: Optional[int] = Field(None, ge=1)

class JournalLineResponse(JournalLineBase):
    id: uuid.UUID
    journal_entry_id: uuid.UUID
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    account_type: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class JournalEntryBase(BaseModel):
    date: dt_date = Field(..., description="Accounting effective date")
    description: str = Field(..., min_length=1, description="Header transaction memo / narration")
    reference: Optional[str] = Field(None, max_length=100, description="External reference (e.g. INV-1002, PO-441)")

class JournalEntryCreate(JournalEntryBase):
    entry_number: Optional[str] = Field(None, max_length=50, description="Optional manual entry # (auto-generated if omitted)")
    status: JournalEntryStatus = Field(default=JournalEntryStatus.DRAFT, description="Initial status (DRAFT or POSTED)")
    lines: List[JournalLineCreate] = Field(default_factory=list, description="Array of multi-line debit/credit entries")
    auto_post: bool = Field(default=False, description="If True, immediately validates double-entry balance and posts to ledger")

    @model_validator(mode="after")
    def validate_double_entry_balance(self) -> "JournalEntryCreate":
        if self.lines and len(self.lines) >= 2:
            tot_deb = sum(l.debit for l in self.lines)
            tot_cred = sum(l.credit for l in self.lines)
            if tot_deb != tot_cred:
                raise ValueError(f"Journal entry is unbalanced: total debit ({tot_deb}) != total credit ({tot_cred})")
        return self

class JournalEntryUpdate(BaseModel):
    date: Optional[dt_date] = None
    description: Optional[str] = Field(None, min_length=1)
    reference: Optional[str] = None
    lines: Optional[List[JournalLineCreate]] = None

class JournalEntryPostRequest(BaseModel):
    posted_by: Optional[str] = Field("Authorized Accountant", max_length=100)

class JournalEntryReverseRequest(BaseModel):
    date: Optional[dt_date] = Field(None, description="Date for reversal entry (defaults to today)")
    description: Optional[str] = Field(None, description="Custom narration for the reversal")
    posted_by: Optional[str] = Field("Authorized Accountant", max_length=100)

class JournalEntryResponse(JournalEntryBase):
    id: uuid.UUID
    company_id: uuid.UUID
    entry_number: str
    status: JournalEntryStatus
    posted_at: Optional[dt_datetime] = None
    posted_by: Optional[str] = None
    reversal_of_id: Optional[uuid.UUID] = None
    reversed_by_id: Optional[uuid.UUID] = None
    is_reversed: bool = False
    reversal_entry_number: Optional[str] = None
    reversed_entry_number: Optional[str] = None
    lines: List[JournalLineResponse] = []
    total_debit: Decimal = Decimal("0.0000")
    total_credit: Decimal = Decimal("0.0000")
    is_balanced: bool = True
    created_at: dt_datetime
    updated_at: dt_datetime

    model_config = ConfigDict(from_attributes=True)
