from fastapi import APIRouter
from app.api.v1.companies import router as companies_router
from app.api.v1.accounts import router as accounts_router
from app.api.v1.journal import router as journal_router
from app.api.v1.ledger import router as ledger_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.reports import router as reports_router
from app.api.v1.financial_analysis import router as financial_analysis_router
from app.api.v1.exports import router as exports_router
from app.api.v1.audit import router as audit_router
from app.api.v1.simulations import router as simulations_router
from app.api.v1.ai_intelligence import router as ai_intelligence_router

api_router = APIRouter()
api_router.include_router(companies_router)
api_router.include_router(accounts_router)
api_router.include_router(journal_router)
api_router.include_router(ledger_router)
api_router.include_router(dashboard_router)
api_router.include_router(reports_router)
api_router.include_router(financial_analysis_router)
api_router.include_router(exports_router)
api_router.include_router(audit_router)
api_router.include_router(simulations_router)
api_router.include_router(ai_intelligence_router)


