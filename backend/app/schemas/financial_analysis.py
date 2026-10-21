import uuid
from datetime import date as dt_date, datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class RatioItem(BaseModel):
    id: str
    name: str
    category: str = Field(..., description="'LIQUIDITY', 'PROFITABILITY', 'SOLVENCY', or 'EFFICIENCY'")
    value: Optional[Decimal] = None
    formatted_value: str
    unit: str = Field(..., description="'x', '%', etc.")
    formula: str
    status: str = Field(..., description="'AVAILABLE', 'UNAVAILABLE', or 'WARNING'")
    status_label: Optional[str] = None
    explanation: str
    previous_value: Optional[Decimal] = None
    change_pct: Optional[Decimal] = None

    model_config = ConfigDict(from_attributes=True)


class RatioCategorySummary(BaseModel):
    category: str
    title: str
    description: str
    ratios: List[RatioItem]

    model_config = ConfigDict(from_attributes=True)


class FinancialRatioReport(BaseModel):
    company_id: uuid.UUID
    company_name: str
    currency: str
    as_of_date: dt_date
    period_start: dt_date
    period_end: dt_date
    categories: List[RatioCategorySummary]
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class HealthIndicator(BaseModel):
    id: str
    title: str
    status: str = Field(..., description="'FAVORABLE', 'CAUTION', 'UNFAVORABLE', or 'INSUFFICIENT_DATA'")
    metric: str
    rule: str
    description: str

    model_config = ConfigDict(from_attributes=True)


class PeriodComparisonItem(BaseModel):
    metric_id: str
    name: str
    category: str = Field(..., description="'INCOME_STATEMENT' or 'BALANCE_SHEET'")
    current_value: Decimal
    previous_value: Decimal
    absolute_change: Decimal
    percentage_change: Optional[Decimal] = None
    formatted_change: str
    trend: str = Field(..., description="'UP', 'DOWN', 'FLAT', or 'UNAVAILABLE'")
    is_favorable: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)


class PeriodComparisonReport(BaseModel):
    company_id: uuid.UUID
    company_name: str
    currency: str
    current_period_label: str
    previous_period_label: str
    items: List[PeriodComparisonItem]
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TrendPoint(BaseModel):
    date: dt_date
    label: str
    revenue: Decimal
    expenses: Decimal
    net_income: Decimal
    assets: Decimal
    liabilities: Decimal
    equity: Decimal

    model_config = ConfigDict(from_attributes=True)


class FinancialTrendsReport(BaseModel):
    company_id: uuid.UUID
    currency: str
    interval: str
    points: List[TrendPoint]
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FinancialAnalysisKPIs(BaseModel):
    total_revenue: Decimal
    total_expenses: Decimal
    net_income: Decimal
    gross_profit: Optional[Decimal] = None
    profit_margin: Optional[Decimal] = None
    total_assets: Decimal
    total_liabilities: Decimal
    total_equity: Decimal

    model_config = ConfigDict(from_attributes=True)


class FinancialAnalysisSummaryReport(BaseModel):
    company_id: uuid.UUID
    company_name: str
    currency: str
    period_start: dt_date
    period_end: dt_date
    as_of_date: dt_date
    kpis: FinancialAnalysisKPIs
    health_indicators: List[HealthIndicator]
    ratios: List[RatioItem]
    trends: List[TrendPoint]
    comparison: List[PeriodComparisonItem]
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)

