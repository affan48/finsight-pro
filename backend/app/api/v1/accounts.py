import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company_id
from app.models.account import AccountType
from app.schemas.account import (
    AccountCreate, AccountUpdate, AccountResponse, AccountTreeResponse
)
from app.services import account_service
from app.services.account_service import (
    DuplicateAccountCodeError,
    ParentAccountOwnershipError,
    InactiveParentError,
    CircularReferenceError,
    AccountInUseError,
    AccountServiceError,
)

router = APIRouter(prefix="/accounts", tags=["Chart of Accounts"])

@router.get("", response_model=List[AccountResponse])
def get_accounts(
    search: Optional[str] = Query(None, description="Search by account code, name, or description"),
    type: Optional[AccountType] = Query(None, description="Filter by account type"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    is_postable: Optional[bool] = Query(None, description="Filter by postable status"),
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """List and filter chart of accounts for the active company."""
    return account_service.list_accounts(
        db=db,
        company_id=company_id,
        search=search,
        account_type=type,
        is_active=is_active,
        is_postable=is_postable,
    )

@router.get("/tree", response_model=List[AccountTreeResponse])
def get_accounts_tree(
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """Retrieve full hierarchical tree of accounts."""
    return account_service.get_account_tree(db=db, company_id=company_id)

@router.post("", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(
    account_in: AccountCreate,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """Create a new account in the Chart of Accounts."""
    try:
        account = account_service.create_account(
            db=db,
            company_id=company_id,
            account_in=account_in
        )
        # Fetch formatted response
        accounts = account_service.list_accounts(
            db=db,
            company_id=company_id,
            search=account.code
        )
        for a in accounts:
            if a.id == account.id:
                return a
        # Fallback direct response
        return AccountResponse.model_validate(account)
    except DuplicateAccountCodeError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except (ParentAccountOwnershipError, InactiveParentError, CircularReferenceError, AccountServiceError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/seed", status_code=status.HTTP_200_OK)
def seed_demo_accounts(
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """Seed realistic standard GAAP/IFRS SaaS demo chart of accounts."""
    count = account_service.seed_default_chart_of_accounts(db=db, company_id=company_id)
    return {
        "message": f"Successfully seeded {count} standard accounts for the company.",
        "account_count": count
    }

@router.get("/{account_id}", response_model=AccountResponse)
def get_account_detail(
    account_id: uuid.UUID,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """Get single account detail."""
    account = account_service.get_account(db=db, company_id=company_id, account_id=account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Account '{account_id}' not found."
        )
    accounts = account_service.list_accounts(db=db, company_id=company_id, search=account.code)
    for a in accounts:
        if a.id == account.id:
            return a
    return AccountResponse.model_validate(account)

@router.put("/{account_id}", response_model=AccountResponse)
def update_account(
    account_id: uuid.UUID,
    account_in: AccountUpdate,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """Update an existing account."""
    try:
        updated = account_service.update_account(
            db=db,
            company_id=company_id,
            account_id=account_id,
            account_in=account_in,
        )
        accounts = account_service.list_accounts(db=db, company_id=company_id, search=updated.code)
        for a in accounts:
            if a.id == updated.id:
                return a
        return AccountResponse.model_validate(updated)
    except DuplicateAccountCodeError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except (ParentAccountOwnershipError, InactiveParentError, CircularReferenceError, AccountServiceError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    account_id: uuid.UUID,
    company_id: uuid.UUID = Depends(get_current_company_id),
    db: Session = Depends(get_db),
):
    """Delete an account if it has no child accounts or transactions."""
    try:
        account_service.delete_account(
            db=db,
            company_id=company_id,
            account_id=account_id
        )
        return None
    except AccountInUseError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except AccountServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

