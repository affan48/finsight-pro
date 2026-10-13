import uuid
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyUpdate
from app.core.config import settings

def get_or_create_default_company(db: Session) -> Company:
    """Fetch existing default company or initialize the first company for Day 1."""
    stmt = select(Company).limit(1)
    company = db.execute(stmt).scalar_one_or_none()
    
    if not company:
        company = Company(
            name=settings.DEFAULT_COMPANY_NAME,
            legal_name=f"{settings.DEFAULT_COMPANY_NAME}, Delaware C-Corp",
            currency=settings.DEFAULT_CURRENCY,
            fiscal_year_start_month=settings.DEFAULT_FISCAL_YEAR_START_MONTH,
            timezone="America/New_York",
            tax_id="XX-XXXXXXX"
        )
        db.add(company)
        db.commit()
        db.refresh(company)
    
    return company

def get_company(db: Session, company_id: uuid.UUID) -> Optional[Company]:
    """Get company by its UUID."""
    return db.get(Company, company_id)

def update_company(db: Session, company_id: uuid.UUID, company_in: CompanyUpdate) -> Company:
    """Update company settings."""
    company = db.get(Company, company_id)
    if not company:
        raise ValueError(f"Company {company_id} not found")

    update_data = company_in.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(company, field, val)
        
    db.commit()
    db.refresh(company)
    return company

