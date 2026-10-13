import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.database import get_db
from app.api.deps import get_current_company
from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyUpdate, CompanyResponse
from app.services import company_service

router = APIRouter(prefix="/companies", tags=["Companies & Settings"])

@router.get("/current", response_model=CompanyResponse)
def get_active_company(company: Company = Depends(get_current_company)):
    """Retrieve settings for the currently active company."""
    return company

@router.put("/current", response_model=CompanyResponse)
def update_active_company(
    company_in: CompanyUpdate,
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db)
):
    """Update company settings (name, currency, fiscal year, tax id, timezone)."""
    try:
        updated = company_service.update_company(db, company.id, company_in)
        return updated
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("", response_model=List[CompanyResponse])
def list_companies(db: Session = Depends(get_db)):
    """List all companies."""
    stmt = select(Company).order_by(Company.name.asc())
    return db.execute(stmt).scalars().all()

@router.post("", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
def create_company(company_in: CompanyCreate, db: Session = Depends(get_db)):
    """Create a new company entity."""
    new_company = Company(
        name=company_in.name,
        legal_name=company_in.legal_name,
        currency=company_in.currency,
        fiscal_year_start_month=company_in.fiscal_year_start_month,
        tax_id=company_in.tax_id,
        timezone=company_in.timezone
    )
    db.add(new_company)
    db.commit()
    db.refresh(new_company)
    return new_company

