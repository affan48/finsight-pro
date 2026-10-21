import uuid
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.company import Company
from app.models.journal import JournalEntry, JournalEntryStatus
from app.schemas.company import CompanyCreate, CompanyUpdate
from app.core.config import settings


def get_or_create_default_company(db: Session) -> Company:
    """Fetch existing default company or initialize the first company with global defaults."""
    stmt = select(Company).limit(1)
    company = db.execute(stmt).scalar_one_or_none()

    if not company:
        company = Company(
            name=settings.DEFAULT_COMPANY_NAME,
            legal_name=f"{settings.DEFAULT_COMPANY_NAME}, Delaware C-Corp",
            currency=settings.DEFAULT_CURRENCY,
            fiscal_year_start_month=settings.DEFAULT_FISCAL_YEAR_START_MONTH,
            fiscal_year_start_day=1,
            timezone="America/New_York",
            tax_id="XX-XXXXXXX",
            country="US",
            date_format="MM/DD/YYYY",
            number_format="STANDARD",
            accounting_framework="US_GAAP",
            industry="SAAS_TECH",
            tax_label="Sales Tax",
            tax_rate=0.00,
            tax_is_inclusive=False,
        )
        db.add(company)
        db.commit()
        db.refresh(company)

    return company


def get_company(db: Session, company_id: uuid.UUID) -> Optional[Company]:
    """Get company by its UUID."""
    return db.get(Company, company_id)


def update_company(db: Session, company_id: uuid.UUID, company_in: CompanyUpdate) -> Company:
    """
    Update company settings with accounting integrity safeguards.
    Enforces that base currency cannot be modified once journal transactions are posted.
    """
    company = db.get(Company, company_id)
    if not company:
        raise ValueError(f"Company {company_id} not found")

    update_data = company_in.model_dump(exclude_unset=True)

    # Base Currency Protection: prevent changing currency if posted transactions exist
    if "currency" in update_data and update_data["currency"] != company.currency:
        posted_count = db.execute(
            select(func.count(JournalEntry.id)).where(
                JournalEntry.company_id == company_id,
                JournalEntry.status == JournalEntryStatus.POSTED,
            )
        ).scalar() or 0

        if posted_count > 0:
            raise ValueError(
                f"Cannot change base currency from '{company.currency}' to '{update_data['currency']}' "
                f"because {posted_count} posted journal transaction(s) exist in this company. "
                "Altering the base currency would corrupt historical accounting records and invalidate the trial balance. "
                "Please configure a new entity for a different operating currency."
            )

    for field, val in update_data.items():
        setattr(company, field, val)

    db.commit()
    db.refresh(company)
    return company
