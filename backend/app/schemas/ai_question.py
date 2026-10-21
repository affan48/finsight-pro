import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class FinancialQuestionRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    as_of_date: Optional[date] = None
    language: Optional[str] = "auto"  # auto, en, ur_roman


class FinancialSourceReference(BaseModel):
    report_type: str  # INCOME_STATEMENT, BALANCE_SHEET, TRIAL_BALANCE, RATIOS, AUDIT_FINDINGS, GENERAL_LEDGER
    metric_or_account: str
    value: str
    period_or_date: str
    note: Optional[str] = None


class FinancialQuestionResponse(BaseModel):
    question: str
    detected_intent: str
    language: str
    answer: str
    key_metrics: Dict[str, str]
    sources: List[FinancialSourceReference]
    limitations: List[str]
    is_llm_generated: bool
    llm_provider: Optional[str] = None
    confidence_level: str  # HIGH, MEDIUM, LOW
    suggested_followups: List[str]

