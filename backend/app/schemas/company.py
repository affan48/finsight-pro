import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

class CompanyBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Company trading name")
    legal_name: Optional[str] = Field(None, max_length=255, description="Registered legal name")
    currency: str = Field("USD", min_length=3, max_length=3, description="Default 3-letter currency code")
    fiscal_year_start_month: int = Field(1, ge=1, le=12, description="Month fiscal year begins (1-12)")
    tax_id: Optional[str] = Field(None, max_length=50, description="Tax ID / EIN")
    timezone: str = Field("UTC", max_length=50, description="Company operational timezone")

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: str) -> str:
        return v.strip().upper()

class CompanyCreate(CompanyBase):
    pass

class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    legal_name: Optional[str] = Field(None, max_length=255)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    fiscal_year_start_month: Optional[int] = Field(None, ge=1, le=12)
    tax_id: Optional[str] = Field(None, max_length=50)
    timezone: Optional[str] = Field(None, max_length=50)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return v.strip().upper()
        return v

class CompanyResponse(CompanyBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

