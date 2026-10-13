import uuid
from typing import Optional
from fastapi import Header, HTTPException, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services import company_service
from app.models.company import Company

def get_current_company(
    x_company_id: Optional[str] = Header(None, alias="X-Company-Id"),
    db: Session = Depends(get_db)
) -> Company:
    """
    Enforces company ownership at the API layer.
    Extracts X-Company-Id header or resolves the active single company.
    """
    if x_company_id:
        try:
            cid = uuid.UUID(x_company_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid X-Company-Id header format. Must be a valid UUID."
            )
        company = company_service.get_company(db, cid)
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Company with ID '{x_company_id}' not found."
            )
        return company

    # Fallback to default single company
    return company_service.get_or_create_default_company(db)

def get_current_company_id(
    company: Company = Depends(get_current_company)
) -> uuid.UUID:
    """Dependency that returns current company's UUID."""
    return company.id

