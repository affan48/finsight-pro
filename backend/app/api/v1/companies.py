import uuid
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.database import get_db
from app.api.deps import get_current_company
from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyUpdate, CompanyResponse
from app.services import company_service, template_service
from app.core.internationalization import (
    COUNTRY_PRESETS,
    BUSINESS_INDUSTRIES,
    CountryPreset,
    IndustryDefinition,
)

router = APIRouter(prefix="/companies", tags=["Companies & Settings"])


# ==============================================================================
# 1. INTERNATIONAL PRESETS & INDUSTRIES
# ==============================================================================

@router.get("/presets", response_model=List[CountryPreset])
def get_country_presets():
    """Retrieve supported international country presets (Pakistan, US, UK, UAE, India, Saudi Arabia, etc.)."""
    return list(COUNTRY_PRESETS.values())


@router.get("/industries", response_model=List[IndustryDefinition])
def get_business_industries():
    """Retrieve supported business industry categories and recommended templates."""
    return BUSINESS_INDUSTRIES


# ==============================================================================
# 2. CHART OF ACCOUNTS TEMPLATES
# ==============================================================================

@router.get("/templates")
def list_coa_templates():
    """List available Chart of Accounts templates (Pakistan Mercantile, SaaS, Retail, Services)."""
    return template_service.list_templates()


@router.get("/templates/{template_id}/preview")
def preview_coa_template(
    template_id: str,
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Previews a Chart of Accounts template against the active company.
    Identifies existing accounts and missing accounts eligible for additive insertion.
    """
    try:
        return template_service.preview_template_against_company(db, company.id, template_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/templates/{template_id}/apply")
def apply_coa_template(
    template_id: str,
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Safely and additively applies missing accounts from a template to the active company.
    Existing accounts and historical journal entries are completely preserved and never modified.
    """
    try:
        return template_service.apply_template_to_company(db, company.id, template_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


# ==============================================================================
# 3. COMPANY ENTITY CRUD & SETTINGS
# ==============================================================================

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
    """
    Update company configuration (name, country, currency, timezone, date/number formats, fiscal calendar, industry, tax).
    Enforces that base currency cannot be modified if posted transactions already exist.
    """
    try:
        updated = company_service.update_company(db, company.id, company_in)
        return updated
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("", response_model=List[CompanyResponse])
def list_companies(db: Session = Depends(get_db)):
    """List all companies."""
    stmt = select(Company).order_by(Company.name.asc())
    return db.execute(stmt).scalars().all()


@router.post("", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
def create_company(company_in: CompanyCreate, db: Session = Depends(get_db)):
    """Create a new company entity with multi-country configuration."""
    new_company = Company(
        name=company_in.name,
        legal_name=company_in.legal_name,
        currency=company_in.currency,
        fiscal_year_start_month=company_in.fiscal_year_start_month,
        fiscal_year_start_day=company_in.fiscal_year_start_day,
        tax_id=company_in.tax_id,
        timezone=company_in.timezone,
        country=company_in.country,
        date_format=company_in.date_format,
        number_format=company_in.number_format,
        accounting_framework=company_in.accounting_framework,
        industry=company_in.industry,
        tax_label=company_in.tax_label,
        tax_rate=company_in.tax_rate,
        tax_is_inclusive=company_in.tax_is_inclusive,
    )
    db.add(new_company)
    db.commit()
    db.refresh(new_company)
    return new_company
