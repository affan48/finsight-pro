import uuid
from datetime import date as dt_date, datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.models.account import AccountType


# ==============================================================================
# TRIAL BALANCE SCHEMAS
# ==============================================================================

class TrialBalanceItem(BaseModel):
    account_id: uuid.UUID
    account_code: str
    account_name: str
    account_type: AccountType
    parent_code: Optional[str] = None
    parent_name: Optional[str] = None
    normal_balance: str = Field(..., description="'Debit' for Asset/Expense, 'Credit' for Liability/Equity/Revenue")
    total_debits: Decimal = Field(..., description="Gross posted debits for this account")
    total_credits: Decimal = Field(..., description="Gross posted credits for this account")
    debit_balance: Decimal = Field(..., description="Net debit balance (if Net Dr > 0, else 0)")
    credit_balance: Decimal = Field(..., description="Net credit balance (if Net Cr > 0, else 0)")

    model_config = ConfigDict(from_attributes=True)


class TrialBalanceReport(BaseModel):
    company_id: uuid.UUID
    company_name: str
    currency: str
    as_of_date: dt_date
    accounts: List[TrialBalanceItem]
    total_debits: Decimal = Field(..., description="Sum of all debit balances")
    total_credits: Decimal = Field(..., description="Sum of all credit balances")
    difference: Decimal = Field(..., description="Absolute difference between total debits and credits")
    is_balanced: bool = Field(..., description="True if total debits == total credits")
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# INCOME STATEMENT SCHEMAS
# ==============================================================================

class IncomeStatementItem(BaseModel):
    account_id: uuid.UUID
    account_code: str
    account_name: str
    account_type: AccountType
    parent_code: Optional[str] = None
    parent_name: Optional[str] = None
    category: str = Field(..., description="'REVENUE', 'COGS', or 'OPERATING_EXPENSE'")
    amount: Decimal = Field(..., description="Net period activity balance for this account")

    model_config = ConfigDict(from_attributes=True)


class IncomeStatementSection(BaseModel):
    title: str
    items: List[IncomeStatementItem]
    total: Decimal

    model_config = ConfigDict(from_attributes=True)


class IncomeStatementReport(BaseModel):
    company_id: uuid.UUID
    company_name: str
    currency: str
    start_date: dt_date
    end_date: dt_date
    revenue: IncomeStatementSection
    cogs: Optional[IncomeStatementSection] = None
    gross_profit: Optional[Decimal] = None
    operating_expenses: IncomeStatementSection
    operating_income: Optional[Decimal] = None
    total_revenue: Decimal
    total_expenses: Decimal
    net_income: Decimal = Field(..., description="Total Revenue - Total Expenses (Positive = Profit, Negative = Loss)")
    is_profit: bool
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# BALANCE SHEET SCHEMAS
# ==============================================================================

class BalanceSheetItem(BaseModel):
    account_id: uuid.UUID
    account_code: str
    account_name: str
    account_type: AccountType
    parent_code: Optional[str] = None
    parent_name: Optional[str] = None
    subcategory: str = Field(..., description="'CURRENT_ASSET', 'NON_CURRENT_ASSET', 'CURRENT_LIABILITY', 'LONG_TERM_LIABILITY', or 'EQUITY'")
    balance: Decimal = Field(..., description="Account balance as of date (Dr-Cr for Assets; Cr-Dr for Liab/Equity)")

    model_config = ConfigDict(from_attributes=True)


class BalanceSheetSection(BaseModel):
    title: str
    items: List[BalanceSheetItem]
    total: Decimal

    model_config = ConfigDict(from_attributes=True)


class BalanceSheetReport(BaseModel):
    company_id: uuid.UUID
    company_name: str
    currency: str
    as_of_date: dt_date
    fiscal_year_start: dt_date

    # Assets
    current_assets: BalanceSheetSection
    non_current_assets: BalanceSheetSection
    total_assets: Decimal

    # Liabilities
    current_liabilities: BalanceSheetSection
    long_term_liabilities: BalanceSheetSection
    total_liabilities: Decimal

    # Equity
    equity_accounts: BalanceSheetSection
    prior_unclosed_earnings: Decimal = Field(..., description="Net unclosed revenue minus expenses from prior fiscal years")
    current_period_earnings: Decimal = Field(..., description="Net revenue minus expenses from current fiscal year start to as_of_date")
    total_retained_earnings: Decimal = Field(..., description="Total cumulative unclosed earnings (prior + current)")
    total_equity: Decimal = Field(..., description="Sum of equity accounts + total cumulative unclosed earnings")

    # Reconciliation
    total_liabilities_and_equity: Decimal = Field(..., description="Total Liabilities + Total Equity")
    difference: Decimal = Field(..., description="Total Assets - Total Liabilities & Equity")
    is_balanced: bool = Field(..., description="True if Total Assets == Total Liabilities + Total Equity")
    reconciliation_note: Optional[str] = None
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)

