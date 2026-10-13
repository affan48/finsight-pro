import uuid
from typing import Dict
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company
from app.models.company import Company
from app.models.account import Account, AccountType
from app.schemas.dashboard import DashboardSummaryResponse, AccountTypeSummary
from app.schemas.company import CompanyResponse
from app.services import account_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """Calculates finance dashboard summary KPIs for the active company."""
    company_id = company.id

    # Total counts
    total_accounts = db.execute(
        select(func.count(Account.id)).where(Account.company_id == company_id)
    ).scalar() or 0

    active_accounts = db.execute(
        select(func.count(Account.id)).where(
            Account.company_id == company_id,
            Account.is_active == True
        )
    ).scalar() or 0

    inactive_accounts = total_accounts - active_accounts

    postable_accounts = db.execute(
        select(func.count(Account.id)).where(
            Account.company_id == company_id,
            Account.is_postable == True
        )
    ).scalar() or 0

    header_accounts = total_accounts - postable_accounts

    # Type breakdown
    type_breakdown: Dict[str, AccountTypeSummary] = {}
    for acct_type in AccountType:
        count = db.execute(
            select(func.count(Account.id)).where(
                Account.company_id == company_id,
                Account.type == acct_type
            )
        ).scalar() or 0

        active_cnt = db.execute(
            select(func.count(Account.id)).where(
                Account.company_id == company_id,
                Account.type == acct_type,
                Account.is_active == True
            )
        ).scalar() or 0

        postable_cnt = db.execute(
            select(func.count(Account.id)).where(
                Account.company_id == company_id,
                Account.type == acct_type,
                Account.is_postable == True
            )
        ).scalar() or 0

        type_breakdown[acct_type.value] = AccountTypeSummary(
            count=count,
            active_count=active_cnt,
            postable_count=postable_cnt
        )

    # Recent accounts
    recent = account_service.list_accounts(db=db, company_id=company_id)
    recent_accounts = sorted(recent, key=lambda a: a.created_at, reverse=True)[:5]

    return DashboardSummaryResponse(
        company=CompanyResponse.model_validate(company),
        total_accounts=total_accounts,
        active_accounts=active_accounts,
        inactive_accounts=inactive_accounts,
        postable_accounts=postable_accounts,
        header_accounts=header_accounts,
        type_breakdown=type_breakdown,
        recent_accounts=recent_accounts
    )

