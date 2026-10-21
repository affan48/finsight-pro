import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class CompanyBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Company trading name")
    legal_name: Optional[str] = Field(None, max_length=255, description="Registered legal name")
    currency: str = Field("USD", min_length=3, max_length=3, description="Default 3-letter currency code")
    fiscal_year_start_month: int = Field(1, ge=1, le=12, description="Month fiscal year begins (1-12)")
    fiscal_year_start_day: int = Field(1, ge=1, le=31, description="Day fiscal year begins (1-31)")
    tax_id: Optional[str] = Field(None, max_length=50, description="Tax ID / NTN / VAT TRN / EIN")
    timezone: str = Field("UTC", max_length=50, description="Company operational timezone")

    # Multi-country international configuration
    country: str = Field("US", min_length=2, max_length=2, description="ISO 3166-1 alpha-2 country code")
    date_format: str = Field("MM/DD/YYYY", max_length=20, description="Preferred date display format")
    number_format: str = Field("STANDARD", max_length=30, description="'STANDARD' or 'INDIAN_PAKISTANI'")
    accounting_framework: str = Field("US_GAAP", max_length=50, description="Accounting framework standard preference")
    industry: str = Field("SAAS_TECH", max_length=50, description="Business industry category")

    # Tax configuration foundation
    tax_label: Optional[str] = Field("Tax", max_length=50, description="Tax label, e.g. 'GST', 'Sales Tax', 'VAT'")
    tax_rate: Optional[Decimal] = Field(Decimal("0.00"), ge=0, le=100, description="Standard tax percentage rate")
    tax_is_inclusive: bool = Field(False, description="Whether tax is inclusive in gross pricing")

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: str) -> str:
        return v.strip().upper()

    @field_validator("country")
    @classmethod
    def validate_country(cls, v: str) -> str:
        return v.strip().upper()


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    legal_name: Optional[str] = Field(None, max_length=255)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    fiscal_year_start_month: Optional[int] = Field(None, ge=1, le=12)
    fiscal_year_start_day: Optional[int] = Field(None, ge=1, le=31)
    tax_id: Optional[str] = Field(None, max_length=50)
    timezone: Optional[str] = Field(None, max_length=50)

    country: Optional[str] = Field(None, min_length=2, max_length=2)
    date_format: Optional[str] = Field(None, max_length=20)
    number_format: Optional[str] = Field(None, max_length=30)
    accounting_framework: Optional[str] = Field(None, max_length=50)
    industry: Optional[str] = Field(None, max_length=50)

    tax_label: Optional[str] = Field(None, max_length=50)
    tax_rate: Optional[Decimal] = Field(None, ge=0, le=100)
    tax_is_inclusive: Optional[bool] = Field(None)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return v.strip().upper()
        return v

    @field_validator("country")
    @classmethod
    def validate_country(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return v.strip().upper()
        return v


class CompanyResponse(CompanyBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
