from datetime import date
from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company
from app.models.company import Company
from app.schemas.ai_question import FinancialQuestionRequest, FinancialQuestionResponse
from app.services import financial_question_service, audit_service, financial_analysis_service, financial_simulation_service

router = APIRouter(prefix="/ai", tags=["AI Financial Intelligence"])


@router.post("/ask", response_model=FinancialQuestionResponse)
def ask_financial_question(
    request: FinancialQuestionRequest,
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Ask FinSight AI: Company-scoped financial question answering in English and Roman Urdu.
    Translates user questions into authoritative financial tool lookups and returns verified figures with source citations.
    """
    return financial_question_service.answer_financial_question(
        db, company,
        question=request.question,
        as_of_date=request.as_of_date,
    )


@router.get("/insights", response_model=Dict[str, Any])
def get_ai_insights_overview(
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    AI Insights Overview Dashboard: Unified intelligence summary combining Smart Audit findings,
    financial exposure, financial health status, and recent What-If simulations.
    """
    today = date.today()
    audit_kpis = audit_service.get_audit_kpis(db, company)
    ratios_summary = financial_analysis_service.get_financial_analysis_summary(db, company, end_date=today)
    saved_scenarios = financial_simulation_service.list_saved_scenarios(db, company.id)

    return {
        "company_id": company.id,
        "company_name": company.name,
        "currency": company.currency,
        "audit_kpis": audit_kpis,
        "health_indicators": ratios_summary.health_indicators,
        "key_ratios": [r for r in ratios_summary.ratios[:4]],
        "recent_simulations": saved_scenarios[:3],
    }
