import uuid
from datetime import date as dt_date
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.models.account import AccountType

class LedgerTransaction(BaseModel):
    line_id: uuid.UUID
    journal_entry_id: uuid.UUID
    entry_number: str
    date: dt_date
    reference: Optional[str] = None
    description: str
    debit: Decimal
    credit: Decimal
    signed_amount: Decimal = Field(..., description="Internal signed balance change (Debit - Credit)")
    running_balance: Decimal = Field(..., description="Cumulative running signed balance")
    running_balance_type: str = Field(..., description="'Dr' if positive, 'Cr' if negative, or 'Zero'")
    running_balance_formatted: str

    model_config = ConfigDict(from_attributes=True)

class AccountLedgerReport(BaseModel):
    account_id: uuid.UUID
    account_code: str
    account_name: str
    account_type: AccountType
    normal_balance: str = Field(..., description="'Debit' for Asset/Expense, 'Credit' for Liability/Equity/Revenue")
    start_date: Optional[dt_date] = None
    end_date: Optional[dt_date] = None
    opening_balance: Decimal
    opening_balance_type: str
    total_debits: Decimal
    total_credits: Decimal
    net_change: Decimal
    closing_balance: Decimal
    closing_balance_type: str
    closing_balance_formatted: str
    transaction_count: int
    transactions: List[LedgerTransaction] = []

    model_config = ConfigDict(from_attributes=True)

class LedgerAccountSummaryItem(BaseModel):
    account_id: uuid.UUID
    code: str
    name: str
    type: AccountType
    normal_balance: str
    total_debits: Decimal
    total_credits: Decimal
    net_balance: Decimal
    balance_type: str
    balance_formatted: str
    posted_lines_count: int

    model_config = ConfigDict(from_attributes=True)
