import uuid
from typing import Dict, List, Optional
from pydantic import BaseModel, ConfigDict
from app.models.account import AccountType
from app.schemas.account import AccountResponse
from app.schemas.company import CompanyResponse

class AccountTypeSummary(BaseModel):
    count: int
    active_count: int
    postable_count: int

class DashboardSummaryResponse(BaseModel):
    company: CompanyResponse
    total_accounts: int
    active_accounts: int
    inactive_accounts: int
    postable_accounts: int
    header_accounts: int
    type_breakdown: Dict[str, AccountTypeSummary]
    recent_accounts: List[AccountResponse]

    model_config = ConfigDict(from_attributes=True)

