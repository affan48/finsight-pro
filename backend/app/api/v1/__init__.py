from fastapi import APIRouter
from app.api.v1.companies import router as companies_router
from app.api.v1.accounts import router as accounts_router
from app.api.v1.journal import router as journal_router
from app.api.v1.ledger import router as ledger_router
from app.api.v1.dashboard import router as dashboard_router

api_router = APIRouter()
api_router.include_router(companies_router)
api_router.include_router(accounts_router)
api_router.include_router(journal_router)
api_router.include_router(ledger_router)
api_router.include_router(dashboard_router)

