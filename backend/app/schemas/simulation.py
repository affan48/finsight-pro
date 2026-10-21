import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict, Field


class HypotheticalJournalLineInput(BaseModel):
    account_code: str
    account_name: Optional[str] = None
    account_type: Optional[str] = None
    debit: Decimal = Decimal("0.0000")
    credit: Decimal = Decimal("0.0000")
    description: Optional[str] = None


class SimulationScenarioRequest(BaseModel):
    scenario_type: str  # CASH_EQUIPMENT_PURCHASE, CREDIT_EQUIPMENT_PURCHASE, CAPITAL_INJECTION, LOAN_FINANCING, LOAN_REPAYMENT, EXPENSE_INCREASE, EXPENSE_REDUCTION, REVENUE_INCREASE, REVENUE_DECREASE, RECEIVABLE_COLLECTION, CUSTOM
    scenario_name: str
    reporting_date: Optional[date] = None
    amount: Decimal = Field(gt=0, description="Transaction scenario amount must be greater than zero")
    debit_account_code: Optional[str] = None
    credit_account_code: Optional[str] = None
    notes: Optional[str] = None
    save_scenario: bool = False


class AuditImpactSimulationRequest(BaseModel):
    finding_id: uuid.UUID
    reporting_date: Optional[date] = None


class MetricComparison(BaseModel):
    metric_name: str
    baseline_value: Decimal
    simulated_value: Decimal
    difference: Decimal
    percentage_change: Optional[Decimal] = None
    impact_direction: str  # POSITIVE, NEGATIVE, NEUTRAL


class StatementSectionDelta(BaseModel):
    section_name: str
    baseline_total: Decimal
    simulated_total: Decimal
    difference: Decimal


class RatioComparison(BaseModel):
    ratio_id: str
    ratio_name: str
    category: str
    unit: str
    baseline_value: Optional[Decimal] = None
    simulated_value: Optional[Decimal] = None
    difference: Optional[Decimal] = None
    status: str


class SimulationResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    scenario_name: str
    scenario_type: str
    reporting_date: date
    currency: str
    scenario_amount: Decimal
    hypothetical_journal_lines: List[HypotheticalJournalLineInput]
    is_balanced: bool

    # Statement Deltas
    cash_delta: MetricComparison
    total_assets: MetricComparison
    total_liabilities: MetricComparison
    total_equity: MetricComparison
    net_income: MetricComparison
    total_revenue: MetricComparison
    total_expenses: MetricComparison

    # Key Ratios
    ratios: List[RatioComparison]

    # Accounting Equation Integrity Check
    accounting_equation_holds: bool
    reconciliation_message: str

    # Explanation and assumptions
    explanation: str
    assumptions: List[str]
    disclaimer: str

    # Saved scenario ID if persisted
    scenario_id: Optional[uuid.UUID] = None


class AuditImpactSimulationResponse(BaseModel):
    finding_id: uuid.UUID
    finding_title: str
    finding_type: str
    original_entry_number: str
    original_entry_date: date
    transaction_amount: Decimal
    currency: str

    # What the proposed correction reversal does
    reversal_journal_lines: List[HypotheticalJournalLineInput]

    # Impact on financial statements
    net_income: MetricComparison
    total_assets: MetricComparison
    total_liabilities: MetricComparison
    total_equity: MetricComparison
    cash_delta: MetricComparison

    # Accounts affected
    affected_accounts: List[Dict[str, Any]]

    explanation: str
    recommendation: str
    accounting_equation_holds: bool
    disclaimer: str

